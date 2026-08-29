"""Phase 8/9: true-scale SVG / DXF / PDF (full + tiled) pattern export and sheet nesting. All coordinates in mm."""
from __future__ import annotations
import os, json, math, numpy as np
import svgwrite, ezdxf
from shapely.geometry import Polygon
from shapely import affinity
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import letter, A4
from . import flatten as FL

CAL = 50.0          # calibration square mm
PAGES = {"letter": (215.9, 279.4), "a4": (210.0, 297.0)}
PAGE_MARGIN = 10.0
OVERLAP = 12.0
SIMPLIFY_MM = 0.15
SMOOTH_MM = 3.0     # morphological open+close radius on cut outlines: spikes/notches narrower than this vanish, 90° corners survive
SIMPLIFY_OUT_MM = 1.0


class Piece:
    def __init__(self, pid, link, side, thick_mm, uv_mm, faces, meta, folds=None, darts=None):
        self.id, self.link, self.side, self.t, self.meta = pid, link, side, thick_mm, meta
        self.folds = folds or []      # list of ((x,y),(x,y)) mm in uv space: score / fold lines
        self.darts = darts or []      # list of polylines [(x,y),...] mm: relief slits to cut
        loops = FL.boundary_loops(faces)
        outer = Polygon(uv_mm[loops[0]])
        holes = [uv_mm[l] for l in loops[1:] if len(l) >= 3]
        poly = Polygon(outer.exterior.coords, holes).buffer(0)
        for r in (SMOOTH_MM, SMOOTH_MM / 2, 0.0):          # open (kill spikes) then close (fill nicks); back off on thin pieces
            sm = poly.buffer(-r, join_style=1).buffer(2 * r, join_style=1).buffer(-r, join_style=1) if r else poly
            if sm.geom_type == "MultiPolygon":
                sm = max(sm.geoms, key=lambda g: g.area)
            if not sm.is_empty and sm.area > 0.85 * poly.area:
                poly = sm; break
        poly = poly.simplify(SIMPLIFY_OUT_MM)
        if poly.geom_type != "Polygon" or poly.is_empty:
            polys = [g for g in getattr(poly, "geoms", [poly]) if g.geom_type == "Polygon" and not g.is_empty]
            poly = max(polys, key=lambda g: g.area) if polys else Polygon([(0, 0), (1, 0), (1, 1)])
        minx, miny, _, _ = poly.bounds
        self.poly = affinity.translate(poly, -minx, -miny)
        self.folds = [((a[0] - minx, a[1] - miny), (b[0] - minx, b[1] - miny)) for a, b in self.folds]
        self.skive = {k: [[(x - minx, y - miny) for x, y in poly] for poly in v] for k, v in (meta.get("skive") or {}).items()}
        self.darts = [[(x - minx, y - miny) for x, y in d] for d in self.darts]
        self.area_mm2 = float(self.poly.area)
        self.w, self.h = self.poly.bounds[2], self.poly.bounds[3]

    def label(self):
        return f"{self.id}  {self.link} {self.side}  t={self.t:.3f}mm"

    def to_json(self):
        return dict(id=self.id, link=self.link, side=self.side, thickness_mm=self.t, area_mm2=self.area_mm2,
                    bbox_mm=[self.w, self.h], exterior=list(map(list, self.poly.exterior.coords)),
                    holes=[list(map(list, h.coords)) for h in self.poly.interiors],
                    folds=[[list(a), list(b)] for a, b in self.folds], darts=[[list(q) for q in d] for d in self.darts], **self.meta)

    def placed(self, x, y, r):
        """Polygon, folds and darts after rotation r (deg) about the origin and translation to (x, y)."""
        poly = affinity.rotate(self.poly, r, origin=(0, 0)); bx, by = poly.bounds[:2]
        dx, dy = x - bx, y - by; poly = affinity.translate(poly, dx, dy)
        from shapely.geometry import LineString
        tf = lambda pts: [(q.x + dx, q.y + dy) for q in [affinity.rotate(__import__("shapely.geometry", fromlist=["Point"]).Point(p), r, origin=(0, 0)) for p in pts]]
        return poly, [tf(list(f)) for f in self.folds], [tf(d) for d in self.darts] + [[("skive", k)] + tf(poly) for k, v in self.skive.items() for poly in v]


def _cal_svg(dwg, x, y):
    g = dwg.g(id="calibration")
    g.add(dwg.rect((x, y), (CAL, CAL), fill="none", stroke="black", stroke_width=0.3))
    g.add(dwg.line((x, y + CAL + 6), (x + 100, y + CAL + 6), stroke="black", stroke_width=0.3))
    g.add(dwg.text("100 mm", insert=(x, y + CAL + 10), font_size=3.5, font_family="sans-serif"))
    g.add(dwg.text("MEASURE AFTER PRINTING — MUST BE EXACTLY 50 mm × 50 mm", insert=(x, y - 1.5), font_size=3.0, font_family="sans-serif"))
    dwg.add(g)


def write_svg(path, pieces, placements=None, sheet=None, title=""):
    """placements: list of (x, y, rot_deg) per piece in mm; sheet: (W, H) mm. Physical size = sheet or bbox."""
    if placements is None:
        placements, x = [], 10.0
        for p in pieces:
            placements.append((x, 70.0, 0)); x += p.w + 10
        W, H = x + 110, max([p.h for p in pieces] + [0]) + 90
    else:
        W, H = sheet
    dwg = svgwrite.Drawing(path, size=(f"{W}mm", f"{H}mm"), viewBox=f"0 0 {W} {H}")
    pat = dwg.pattern(id="hatch", size=(2, 2), patternUnits="userSpaceOnUse"); pat.add(dwg.line((0, 0), (2, 2), stroke="green", stroke_width=0.15)); dwg.defs.add(pat)
    dwg.add(dwg.rect((0, 0), (W, H), fill="white", stroke="grey", stroke_width=0.2, stroke_dasharray="2,2"))
    dwg.add(dwg.text(title, insert=(10, 6), font_size=4, font_family="sans-serif"))
    _cal_svg(dwg, W - 115, 8)
    for p, (x, y, r) in zip(pieces, placements):
        poly, folds, darts = p.placed(x, y, r)
        g = dwg.g(id=p.id)
        g.add(dwg.polygon(list(poly.exterior.coords), fill="none", stroke="black", stroke_width=0.3))
        for h in poly.interiors:
            g.add(dwg.polygon(list(h.coords), fill="none", stroke="red", stroke_width=0.3))
        for a, b in folds:
            g.add(dwg.line(a, b, stroke="blue", stroke_width=0.25, stroke_dasharray="3,2"))
        for d in darts:
            if d and d[0][0] == "skive":
                pts = d[1:]; g.add(dwg.polygon(pts, fill="url(#hatch)", stroke="green", stroke_width=0.25))
                cx_, cy_ = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
                lab = "CUT OUT" if float(d[0][1]) < 0.1 else f"skive to {float(d[0][1]):.2f} mm"
                g.add(dwg.text(lab, insert=(cx_ - 8, cy_), font_size=2.5, fill="green", font_family="sans-serif"))
            else:
                g.add(dwg.polyline(d, fill="none", stroke="red", stroke_width=0.35))
        c = poly.representative_point()
        g.add(dwg.text(p.id, insert=(c.x - 8, c.y), font_size=4, font_family="sans-serif"))
        g.add(dwg.text(f"{p.link} {p.side} {p.t:.2f}mm", insert=(c.x - 8, c.y + 5), font_size=2.5, font_family="sans-serif"))
        # grain / orientation arrow (+u of flattening)
        g.add(dwg.line((c.x - 8, c.y + 9), (c.x + 4, c.y + 9), stroke="blue", stroke_width=0.3))
        g.add(dwg.polygon([(c.x + 4, c.y + 7.5), (c.x + 7, c.y + 9), (c.x + 4, c.y + 10.5)], fill="blue"))
        dwg.add(g)
    dwg.save()
    return W, H


def write_dxf(path, pieces, placements=None):
    doc = ezdxf.new("R2010", setup=True); doc.header["$INSUNITS"] = 4  # mm
    msp = doc.modelspace()
    for t in sorted({p.t for p in pieces}):
        doc.layers.add(f"CUT_{t:.4f}mm".replace(".", "p"), color=7)
    doc.layers.add("HOLES", color=1); doc.layers.add("LABELS", color=3); doc.layers.add("CALIBRATION", color=5)
    if placements is None:
        placements, x = [], 10.0
        for p in pieces:
            placements.append((x, 70.0, 0)); x += p.w + 10
    doc.layers.add("FOLD", color=5); doc.layers.add("DART", color=1)
    for p, (x, y, r) in zip(pieces, placements):
        poly, folds, darts = p.placed(x, y, r)
        lay = f"CUT_{p.t:.4f}mm".replace(".", "p")
        msp.add_lwpolyline(list(poly.exterior.coords), close=True, dxfattribs={"layer": lay})
        for h in poly.interiors:
            msp.add_lwpolyline(list(h.coords), close=True, dxfattribs={"layer": "HOLES"})
        for a, b in folds:
            msp.add_line(a, b, dxfattribs={"layer": "FOLD"})
        for d in darts:
            if d and d[0][0] == "skive": msp.add_lwpolyline(d[1:], close=True, dxfattribs={"layer": f"SKIVE_{float(d[0][1]):.2f}mm".replace(".", "p")})
            else: msp.add_lwpolyline(d, dxfattribs={"layer": "DART"})
        c = poly.representative_point()
        msp.add_text(p.label(), height=3, dxfattribs={"layer": "LABELS"}).set_placement((c.x - 8, c.y))
    msp.add_lwpolyline([(0, -70), (CAL, -70), (CAL, -70 + CAL), (0, -70 + CAL)], close=True, dxfattribs={"layer": "CALIBRATION"})
    msp.add_text("MEASURE AFTER CUTTING/PLOTTING: 50 x 50 mm", height=3, dxfattribs={"layer": "CALIBRATION"}).set_placement((0, -75))
    doc.saveas(path)


def _pdf_piece(c, poly, p, ox, oy, H, extras=None):
    """Draw polygon in PDF coords (origin bottom-left, y up) given an offset; H = page height mm for y flip."""
    def P(x, y): return ((x - ox) * mm, (H - (y - oy)) * mm)
    pth = c.beginPath(); pts = list(poly.exterior.coords)
    pth.moveTo(*P(*pts[0]))
    for x, y in pts[1:]:
        pth.lineTo(*P(x, y))
    pth.close(); c.setLineWidth(0.3 * mm); c.drawPath(pth, stroke=1, fill=0)
    for h in poly.interiors:
        pth = c.beginPath(); pts = list(h.coords); pth.moveTo(*P(*pts[0]))
        for x, y in pts[1:]:
            pth.lineTo(*P(x, y))
        pth.close(); c.setStrokeColorRGB(1, 0, 0); c.drawPath(pth, stroke=1, fill=0); c.setStrokeColorRGB(0, 0, 0)
    if extras:
        folds, darts = extras
        c.setDash(2, 1.5); c.setStrokeColorRGB(0, 0, 1)
        for a, b in folds: c.line(*P(*a), *P(*b))
        c.setDash(); c.setStrokeColorRGB(1, 0, 0)
        for d in darts:
            if d and d[0][0] == "skive":
                c.setStrokeColorRGB(0, 0.5, 0); pts = d[1:]
                for q0, q1 in zip(pts, pts[1:] + pts[:1]): c.line(*P(*q0), *P(*q1))
                c.setFont("Helvetica", 5); c.drawString(*P(sum(q[0] for q in pts) / len(pts) - 8, sum(q[1] for q in pts) / len(pts)), "CUT OUT" if float(d[0][1]) < 0.1 else f"skive to {float(d[0][1]):.2f} mm"); c.setStrokeColorRGB(1, 0, 0); continue
            for q0, q1 in zip(d[:-1], d[1:]): c.line(*P(*q0), *P(*q1))
        c.setStrokeColorRGB(0, 0, 0)
    r = poly.representative_point()
    c.setFont("Helvetica", 9); c.drawString(*P(r.x - 8, r.y), p.id)
    c.setFont("Helvetica", 6); c.drawString(*P(r.x - 8, r.y + 4), f"{p.link} {p.side} t={p.t:.3f} mm")


def _pdf_cal(c, x, y, H):
    c.setLineWidth(0.3 * mm)
    c.rect(x * mm, (H - y - CAL) * mm, CAL * mm, CAL * mm, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 6); c.drawString(x * mm, (H - y + 1.5) * mm, "MEASURE AFTER PRINTING - MUST BE EXACTLY 50 x 50 mm")
    c.line(x * mm, (H - y - CAL - 5) * mm, (x + 100) * mm, (H - y - CAL - 5) * mm)
    c.setFont("Helvetica", 6); c.drawString(x * mm, (H - y - CAL - 9) * mm, "100 mm")


def write_pdf_full(path, pieces, placements, sheet, title=""):
    W, H = sheet
    c = canvas.Canvas(path, pagesize=(W * mm, H * mm))
    c.setFont("Helvetica", 8); c.drawString(10 * mm, (H - 6) * mm, title + "   PRINT AT 100% / ACTUAL SIZE - NO 'FIT TO PAGE'")
    _pdf_cal(c, W - 115, 8, H)
    for p, (x, y, r) in zip(pieces, placements):
        poly, folds, darts = p.placed(x, y, r)
        _pdf_piece(c, poly, p, 0, 0, H, (folds, darts))
    c.showPage(); c.save()


def write_pdf_tiled(path, pieces, placements, sheet, page="letter", title=""):
    """Tile a full-scale layout over printer pages with overlap, crosses, page indices and a calibration square per page."""
    W, H = sheet; PW, PH = PAGES[page]
    uw, uh = PW - 2 * PAGE_MARGIN, PH - 2 * PAGE_MARGIN
    step_x, step_y = uw - OVERLAP, uh - OVERLAP
    nx, ny = max(1, math.ceil((W - OVERLAP) / step_x)), max(1, math.ceil((H - OVERLAP) / step_y))
    c = canvas.Canvas(path, pagesize=(PW * mm, PH * mm))
    # cover page: instructions + calibration square
    c.setFont("Helvetica-Bold", 14); c.drawString(PAGE_MARGIN * mm, (PH - 20) * mm, f"{title} — tiled 1:1 template ({page}, {nx}x{ny} pages)")
    c.setFont("Helvetica", 10)
    for i, line in enumerate(["1. Print EVERY page at 100% / Actual Size. DO NOT use 'Fit to Page' or 'Scale to Fit'.",
                              "2. Measure the square below: it must be exactly 50 x 50 mm. On every page the dashed frame must measure",
                              f"   {uw:.1f} x {uh:.1f} mm and the left-margin ticks are 100 mm apart.",
                              f"3. Pages overlap by {OVERLAP:.0f} mm on the right and bottom bands (between the two crosses). Trim one page to the inner",
                              "   cross line, align crosses with the neighbour, tape.",
                              "4. Page order: rows top to bottom, columns left to right; label = row/col.",
                              "5. Cut the paper on the black outline (red = internal hole), place on foam, trace, cut foam."]):
        c.drawString(PAGE_MARGIN * mm, (PH - 32 - 6 * i) * mm, line)
    _pdf_cal(c, PAGE_MARGIN + 10, 90, PH)
    c.showPage()
    placed = []
    for p, (x, y, r) in zip(pieces, placements):
        poly, folds, darts = p.placed(x, y, r)
        placed.append((p, poly, (folds, darts)))
    for row in range(ny):
        for col in range(nx):
            ox, oy = col * step_x - PAGE_MARGIN, row * step_y - PAGE_MARGIN   # layout coords at page origin
            c.saveState()
            pth = c.beginPath(); pth.rect(PAGE_MARGIN * mm, PAGE_MARGIN * mm, uw * mm, uh * mm); c.clipPath(pth, stroke=0)
            for p, poly, ex in placed:
                if poly.bounds[2] < ox or poly.bounds[0] > ox + PW or poly.bounds[3] < oy or poly.bounds[1] > oy + PH:
                    continue
                _pdf_piece(c, poly, p, ox, oy, PH, ex)
            c.restoreState()
            # usable-area frame, overlap band, crosses
            c.setLineWidth(0.2 * mm); c.setDash(2, 2)
            c.rect(PAGE_MARGIN * mm, PAGE_MARGIN * mm, uw * mm, uh * mm, stroke=1, fill=0); c.setDash()
            for (cx, cy) in [(PAGE_MARGIN, PAGE_MARGIN), (PAGE_MARGIN + uw, PAGE_MARGIN), (PAGE_MARGIN, PAGE_MARGIN + uh), (PAGE_MARGIN + uw, PAGE_MARGIN + uh),
                             (PAGE_MARGIN + uw - OVERLAP, PAGE_MARGIN), (PAGE_MARGIN + uw - OVERLAP, PAGE_MARGIN + uh), (PAGE_MARGIN, PAGE_MARGIN + uh - OVERLAP), (PAGE_MARGIN + uw, PAGE_MARGIN + uh - OVERLAP)]:
                c.line((cx - 4) * mm, cy * mm, (cx + 4) * mm, cy * mm); c.line(cx * mm, (cy - 4) * mm, cx * mm, (cy + 4) * mm)
            c.setFont("Helvetica", 7)
            c.drawString(PAGE_MARGIN * mm, (PH - 6) * mm, f"{title}  page {row * nx + col + 1}/{nx * ny}  row {row + 1}/{ny} col {col + 1}/{nx}  overlap {OVERLAP:.0f} mm on right/bottom bands  PRINT AT 100% / ACTUAL SIZE")
            # 100 mm calibration ticks in the left margin (outside the content frame)
            y0 = PH - PAGE_MARGIN - 20
            c.setLineWidth(0.3 * mm)
            c.line(3 * mm, y0 * mm, 8 * mm, y0 * mm); c.line(3 * mm, (y0 - 100) * mm, 8 * mm, (y0 - 100) * mm); c.line(5.5 * mm, y0 * mm, 5.5 * mm, (y0 - 100) * mm)
            c.saveState(); c.translate(2.5 * mm, (y0 - 70) * mm); c.rotate(90); c.setFont("Helvetica", 5); c.drawString(0, 0, "100 mm"); c.restoreState()
            c.showPage()
    c.save()
    return nx, ny


TOP_BAND = 75.0     # mm reserved at the top of every sheet for title + calibration square


def nest(pieces, sheet=(304.8, 1498.6), margin=6.0, edge=8.0):
    """Rectangle nesting (bbox + margin, rotation allowed) into as few sheets as needed. Returns placements + stats."""
    from rectpack import newPacker, PackingMode, MaxRectsBssf
    W, H = sheet[0] - 2 * edge, sheet[1] - 2 * edge - TOP_BAND
    packer = newPacker(mode=PackingMode.Offline, rotation=True, pack_algo=MaxRectsBssf)
    for i, p in enumerate(pieces):
        if not (np.isfinite(p.w) and np.isfinite(p.h)) or p.w < 1 or p.h < 1: continue
        packer.add_rect(min(p.w + margin, W), min(p.h + margin, H), rid=i)
    for _ in range(len(pieces)):
        packer.add_bin(W, H)
    packer.pack()
    sheets = {}
    for b, x, y, w, h, rid in packer.rect_list():
        p = pieces[rid]
        rot = 90 if abs(w - (p.h + margin)) < 1e-6 and abs(h - (p.w + margin)) < 1e-6 and abs(p.w - p.h) > 1e-6 else 0
        sheets.setdefault(b, []).append((rid, (x + edge + margin / 2, y + edge + margin / 2 + TOP_BAND, rot)))
    area = sum(p.area_mm2 for p in pieces)
    used_len = 0.0
    for b, items in sheets.items():
        used_len += max(pieces[r].h if rot == 90 else pieces[r].w for r, (x, y, rot) in items) if False else 0
    stats = dict(n_sheets=len(sheets), total_foam_area_mm2=area, sheet_area_mm2=sheet[0] * sheet[1],
                 utilization=area / (len(sheets) * sheet[0] * sheet[1]) if sheets else 0)
    stats["waste"] = 1 - stats["utilization"]
    # linear stock consumed = extent along the sheet length actually used on each sheet
    lin = 0.0
    for b, items in sheets.items():
        ext = 0.0
        for rid, (x, y, rot) in items:
            p = pieces[rid]; ext = max(ext, y + (p.w if rot == 90 else p.h))
        lin += ext + edge
    stats["linear_stock_mm"] = lin
    return sheets, stats
