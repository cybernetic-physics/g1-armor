"""Self-contained HTML report for the full panel set: WebGL viewer (robot + every pad, click/select), piece browser, nested
sheets per thickness, ROM loss table, coverage, mass/COM, method. Output: results/g1-armor-report.html"""
from __future__ import annotations
import os, re, json, base64, io, numpy as np, trimesh, igl
from PIL import Image
from . import assets as A, model as M, poses as P, panels as PN, clearance as CL, thickness_map as TM
PANELS = os.path.join(A.OUT, "panels")


def b64img(path, w, crop=None, q=80):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def tri16(m, n_max=None):
    if n_max and len(m.faces) > n_max:
        import fast_simplification as fs
        V, F = fs.simplify(np.ascontiguousarray(m.vertices, np.float64), np.ascontiguousarray(m.faces, np.int64), target_count=n_max, agg=7)
        if len(F) >= 50:
            m = trimesh.Trimesh(V, F, process=True)
    Vq = np.round(m.vertices[m.faces].reshape(-1, 3) * 10000).astype(np.int16)   # 0.1 mm units from metres
    return dict(pos=base64.b64encode(Vq.tobytes()).decode(), faces=len(m.faces))


def build():
    J = json.load(open(os.path.join(PANELS, "pads.json"))); pads = J["pads"]; cover = J["coverage"]
    mass = json.load(open(os.path.join(PANELS, "mass.json"))); rom = json.load(open(os.path.join(A.OUT, "rom", "rom_summary.json")))
    hist = json.load(open(os.path.join(A.OUT, "rom", "optimize_history.json"))) if os.path.exists(os.path.join(A.OUT, "rom", "optimize_history.json")) else []
    fk = M.FK(); fk.set(body29=P.stance())
    meshes = []
    for l in CL.links_with_mesh():
        if any(f in l for f in CL.FINGER) or l == "logo_link": continue
        s = PN.surface(l).copy(); s.apply_transform(fk.pose(l)); meshes.append(dict(name=l, kind="robot", **tri16(s, 2500)))
    pm = {p["id"]: p for p in pads}; cm = {r["id"]: r for r in mass["pads"]}
    for p in pads:
        # viewer mesh = the pad's outer surface (patch offset by its local thickness): decimates cleanly, unlike the closed solid
        pf = os.path.join(PANELS, "meshes", f"patch_{p['id']}.stl"); tvf = os.path.join(PANELS, "meshes", f"patch_{p['id']}_tv.npz")
        if os.path.exists(pf):
            s = trimesh.load(pf, force="mesh")
            if os.path.exists(tvf):
                z = np.load(tvf); from scipy.spatial import cKDTree; _, j = cKDTree(z["V"]).query(s.vertices); tv = z["t"][j] * 1e-3
            else:
                tv = np.full(len(s.vertices), p["thickness_mm"] * 1e-3)
            s.vertices = s.vertices + s.vertex_normals * np.maximum(tv, 0.0008)[:, None]
        else:
            s = trimesh.load(os.path.join(PANELS, "meshes", p["stl"]), force="mesh")
        s.apply_transform(fk.pose(p["link"]))
        rec = dict(name=p["id"], kind="foam", t=p["thickness_mm"], **tri16(s, 4000))
        # fold morph: cut mesh (seams/darts open) with matching flat uv, decimated with vertex tracking
        cf = os.path.join(PANELS, "meshes", f"cut_{p['id']}_uv.npz")
        if os.path.exists(cf):
            z = np.load(cf); V, F, uv = z["V"], z["F"].astype(np.int32), z["uv"]
            if len(F) > 1800:
                import fast_simplification as fs
                _, _, collapses = fs.simplify(np.ascontiguousarray(V, np.float64), np.ascontiguousarray(F, np.int64), target_count=1800, agg=7, return_collapses=True)
                Vd, Fd, imap = fs.replay_simplification(np.ascontiguousarray(V, np.float64), np.ascontiguousarray(F, np.int64), collapses)
                if len(Fd) > 30:
                    uvd = np.zeros((len(Vd), 2)); cnt = np.zeros(len(Vd))
                    np.add.at(uvd, imap, uv); np.add.at(cnt, imap, 1); uvd /= np.maximum(cnt, 1)[:, None]
                    V, F, uv = Vd, Fd.astype(np.int32), uvd
            T = fk.pose(p["link"]); Vw = V @ T[:3, :3].T + T[:3, 3]
            rec["m3"] = base64.b64encode(np.round(Vw[F].reshape(-1, 3) * 10000).astype(np.int16).tobytes()).decode()
            # anchor = vertex nearest the flat centroid; the sheet starts on the tangent plane there and wraps outward
            ai = int(np.argmin(np.linalg.norm(uv - uv.mean(0), axis=1)))
            cm = trimesh.Trimesh(Vw, F, process=False); an = cm.vertex_normals[ai]
            if not np.isfinite(an).all() or np.linalg.norm(an) < 1e-6: an = np.array([0, 0, 1.0])
            uvc = uv - uv[ai]
            rec["m2"] = base64.b64encode(np.round(uvc[F].reshape(-1, 2) * 10000).astype(np.int16).tobytes()).decode()
            rec["a3"] = [round(float(x), 5) for x in Vw[ai]]; rec["an"] = [round(float(x), 5) for x in an]
            rec["mn"] = int(len(F) * 3)
        meshes.append(rec)
    outl = {}; sheets = {}; stats = {}
    for t in ("6p35mm", "3p175mm", "1p5875mm"):
        d = os.path.join(A.OUT, "patterns", t)
        if not os.path.exists(os.path.join(d, "pieces.json")): continue
        pj = json.load(open(os.path.join(d, "pieces.json")))
        for q in pj["pieces"]: outl[q["id"]] = dict(ext=[[round(x, 2), round(y, 2)] for x, y in q["exterior"]], holes=[[[round(x, 2), round(y, 2)] for x, y in h] for h in q["holes"]], w=q["bbox_mm"][0], h=q["bbox_mm"][1])
        stats[t] = pj["stats"]; sheets[t] = []
        for k in sorted(pj["sheets"], key=int):
            svg = open(os.path.join(d, f"sheet{k}.svg")).read()
            sheets[t].append(re.sub(r"<\?xml[^>]*\?>", "", svg).replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" style="width:100%;height:auto" ', 1))
    pieces = [dict(id=p["id"], link=p["link"], side=p["side"], t=p["thickness_mm"], area=p["area_cm2"], bbox=p["flat_bbox_mm"], stretch=p.get("strain_p98_pct", p["max_stretch_pct"]), compress=p["max_compress_pct"], ang=p["max_angular_deg"], cls=("installable" if p.get("installable") else "check"), rms=p.get("rms_strain_pct"), seam=p.get("seam"), darts=p.get("darts", 0), folds=p.get("folds", 0), layer=p.get("layer", "base"), skived=0, vol=p["volume_cm3"], mass_g=cm[p["id"]]["mass_g"]["180"] if p["id"] in cm else None) for p in pads]
    data = dict(meshes=meshes, pieces=pieces, outlines=outl, sheets=sheets, stats=stats, cover=cover, mass={k: v for k, v in mass.items() if k != "pads"}, rom=rom, hist=hist, keepouts=TM.keepouts())
    imgs = dict(op=b64img(os.path.join(A.OUT, "thickness", "thickness_op_4up.png"), 1400), foam=b64img(os.path.join(A.OUT, "model", "foam_4up.png"), 1400))
    html = TEMPLATE.replace("__DATA__", json.dumps(data).replace("</script", "<\\/script")).replace("__IMG_OP__", imgs["op"]).replace("__IMG_FOAM__", imgs["foam"])
    out = os.path.join(A.OUT, "g1-armor-report.html"); open(out, "w").write(html); print("html MB", len(html) / 1e6); return out


TEMPLATE = r'''<title>G1 Armor — Neoprene Skin</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
:root{--bg:#EDF0F3;--panel:#FFFFFF;--ink:#151B22;--ink2:#4A5560;--rule:#C9D1D9;--steel:#2C5A85;--y:#E3C02E;--o:#E4761B;--r:#BF2420;--k:#9A3DC4;--g:#2F7D4F;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;--sans:"IBM Plex Sans",system-ui,sans-serif;--disp:"Barlow Condensed","Arial Narrow",Impact,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121820;--panel:#1A2230;--ink:#E6EBF0;--ink2:#9AA7B4;--rule:#2E3A48;--steel:#7FB0DC;--y:#EDCB45;--o:#EE8B3A;--r:#E0463F;--k:#BF6FE3;--g:#5FBF85}}
:root[data-theme="dark"]{--bg:#121820;--panel:#1A2230;--ink:#E6EBF0;--ink2:#9AA7B4;--rule:#2E3A48;--steel:#7FB0DC;--y:#EDCB45;--o:#EE8B3A;--r:#E0463F;--k:#BF6FE3;--g:#5FBF85}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.5;margin:0}
.sheet{max-width:1180px;margin:0 auto;padding:32px 28px 80px}
.tb{display:grid;grid-template-columns:1fr auto;border:1.5px solid var(--ink);background:var(--panel)}
.tb .l{padding:22px 26px;border-right:1.5px solid var(--ink)}
.tb h1{font-family:var(--disp);font-weight:700;font-size:clamp(40px,6vw,72px);line-height:.92;margin:0 0 10px;text-wrap:balance}
.tb p{margin:0;max-width:64ch;color:var(--ink2)}
.tb .meta{display:grid;grid-template-columns:auto auto;font-family:var(--mono);font-size:12px}
.tb .meta div{padding:10px 16px;border-bottom:1px solid var(--rule)}
.tb .meta div:nth-child(odd){color:var(--ink2);border-right:1px solid var(--rule);text-transform:uppercase;letter-spacing:.08em;font-size:10.5px}
.legend{display:flex;gap:18px;flex-wrap:wrap;margin:18px 0 0;font-family:var(--mono);font-size:12px}
.legend span::before{content:"";display:inline-block;width:14px;height:14px;margin-right:7px;vertical-align:-2px;border:1px solid var(--ink)}
.legend .y::before{background:var(--y)}.legend .o::before{background:var(--o)}.legend .r::before{background:var(--r)}.legend .k::before{background:var(--k)}.legend .g::before{background:#BFC5CB}
section{display:grid;grid-template-columns:150px 1fr;gap:28px;margin-top:52px;padding-top:18px;border-top:1.5px solid var(--ink)}
section>aside{font-family:var(--disp);font-weight:600;font-size:22px;line-height:1;text-transform:uppercase;letter-spacing:.02em;color:var(--steel)}
section>aside small{display:block;font-family:var(--mono);font-size:11px;color:var(--ink2);letter-spacing:.08em;margin-top:8px;text-transform:none}
section h2{font-family:var(--disp);font-size:30px;font-weight:600;margin:0 0 10px;line-height:1.05;text-wrap:balance}
section p{max-width:70ch;margin:0 0 12px}
figure{margin:16px 0;background:var(--panel);border:1px solid var(--rule)}figure img{display:block;width:100%}
figcaption{font-family:var(--mono);font-size:11.5px;color:var(--ink2);padding:8px 12px;border-top:1px solid var(--rule)}
.tw{overflow-x:auto;border:1px solid var(--rule);background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
th{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--ink2);text-align:left;padding:9px 12px;border-bottom:1.5px solid var(--ink);white-space:nowrap}
td{padding:7px 12px;border-bottom:1px solid var(--rule);white-space:nowrap}td.dim{color:var(--ink2);font-family:var(--mono);font-size:12px}
.pill{font-family:var(--mono);font-size:11px;padding:2px 7px;border:1px solid currentColor}.ok{color:var(--g)}.bad{color:var(--r)}.warn{color:var(--o)}
.cls{font-family:var(--mono);font-size:11px;padding:2px 7px;border:1px solid currentColor}.cls-zero{color:var(--steel)}.cls-minor{color:var(--g)}.cls-moderate{color:var(--o)}.cls-excessive{color:var(--r)}
.find{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}.find div{background:var(--panel);border:1px solid var(--rule);padding:14px 16px}
.find b{display:block;font-family:var(--disp);font-size:20px;font-weight:600;margin-bottom:4px}.find p{font-size:13.5px;color:var(--ink2);margin:0}
.flow{font-family:var(--mono);font-size:12.5px;line-height:1.9;color:var(--ink2);padding:14px 18px;background:var(--panel);border:1px solid var(--rule);overflow-x:auto}.flow b{color:var(--ink);font-weight:500}
.vw{display:grid;grid-template-columns:1fr 300px;gap:14px}
.canvaswrap{position:relative;background:var(--panel);border:1px solid var(--rule);aspect-ratio:4/3;min-height:440px}
#gl{width:100%;height:100%;display:block;touch-action:none}
.vctl{position:absolute;left:10px;top:10px;display:flex;gap:8px;flex-wrap:wrap;font-family:var(--mono);font-size:11.5px;background:color-mix(in srgb,var(--panel) 85%,transparent);padding:6px 8px;border:1px solid var(--rule);max-width:calc(100% - 20px)}
.vctl button,.tab{font-family:var(--mono);font-size:11.5px;background:var(--panel);color:var(--ink);border:1px solid var(--ink);padding:3px 9px;cursor:pointer}.tab.on{background:var(--ink);color:var(--bg)}
.vctl label{display:flex;align-items:center;gap:5px;cursor:pointer}.sw{display:inline-block;width:10px;height:10px;border:1px solid var(--ink)}
.plist{border:1px solid var(--rule);background:var(--panel);overflow-y:auto;overflow-x:hidden;max-height:600px}
.pl{display:grid;grid-template-columns:14px 1fr auto;gap:8px;align-items:center;padding:7px 10px;border:0;border-bottom:1px solid var(--rule);cursor:pointer;font-size:12px;width:100%;text-align:left;background:none;color:var(--ink);font-family:var(--sans)}
.pl:hover{background:color-mix(in srgb,var(--steel) 8%,var(--panel))}.pl.on{background:color-mix(in srgb,var(--steel) 16%,var(--panel))}.pl b{font-family:var(--mono);font-weight:500}.pl small{color:var(--ink2);font-family:var(--mono);font-size:10.5px}
.pl .dot{width:10px;height:10px;border:1px solid var(--ink)}.ph{font-family:var(--mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);padding:8px 10px 4px;background:var(--bg);position:sticky;top:0}
.pdetail{display:grid;grid-template-columns:320px 1fr;gap:14px;margin-top:14px}.pdz{background:var(--panel);border:1px solid var(--rule);min-height:220px;display:flex;align-items:center;justify-content:center;padding:10px}.pdz svg{max-width:100%;max-height:300px}
.pdt{font-size:13.5px;color:var(--ink2);align-self:center}.pdt b{color:var(--ink);font-family:var(--disp);font-size:22px;font-weight:600;display:block}.pdt table{font-size:12.5px;margin-top:8px}.pdt td{padding:3px 10px 3px 0;border:0;white-space:normal}.pdt td:first-child{color:var(--ink2);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.06em}
.tabs{display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap}.sheetwrap{background:#fff;border:1px solid var(--rule);overflow-x:auto;padding:6px}.sheetwrap svg{max-width:100%;height:auto}.sheetstat{font-family:var(--mono);font-size:12px;color:var(--ink2);margin-bottom:8px}
code{font-family:var(--mono);font-size:.92em}
@media (max-width:900px){section{grid-template-columns:1fr}.tb{grid-template-columns:1fr}.tb .l{border-right:0;border-bottom:1.5px solid var(--ink)}.vw,.pdetail{grid-template-columns:1fr}}
</style>
<div class="sheet">
<div class="tb"><div class="l"><h1>G1 Armor<br>Neoprene Skin</h1><p>Coverage-first neoprene armour for the Unitree G1: every exposed, non-keep-out surface is wrapped in one large continuous panel per link half, flattened on the foam mid-surface with automatic darts, fold lines and skive zones, then validated against 364 000 recorded control ticks so the robot keeps its range of motion.</p>
<div class="legend"><span class="y">1/16" · 1.59 mm</span><span class="o">1/8" · 3.18 mm</span><span class="r">1/4" · 6.35 mm</span><span class="k">keep-out</span><span class="g">no foam / not exposed</span></div></div>
<div class="meta" id="meta"></div></div>

<section><aside>Viewer<small>drag orbit · wheel zoom · right-drag pan</small></aside><div>
<h2>The robot wearing the full set</h2>
<p style="font-size:13px;color:var(--ink2)">Click a piece: it appears as its flat cutting pattern in front of the robot and folds onto its place (seams and darts open as it wraps). Drag the fold slider to scrub.</p>
<p>Two layers, no sanding: a 1/16" <b>base</b> wrap covers each link (one clean outline — any spot that cannot take foam is opened to the edge as a short notch), and <b>top</b> pieces stack on it where the clearance allows more (1/8" where the map permits 1/4", 1/16" where it permits 1/8"). Every piece: opening seam on the hidden side, red relief darts where double curvature exceeds the sheet's stretch (15 / 10 / 8 %), dashed fold lines where the shell creases tighter than 2 t, outlines smoothed to remove mesh jaggies.</p>
<div class="vw"><div class="canvaswrap"><canvas id="gl"></canvas>
<div class="vctl"><label><input type="range" id="fold" min="0" max="1" step="0.01" value="1" style="width:110px"> fold</label><button id="play" type="button">▶ fold</button><label><input type="checkbox" id="c-robot" checked> shells</label><label><input type="checkbox" id="c-6p35" checked> <i class="sw" style="background:var(--r)"></i>1/4"</label><label><input type="checkbox" id="c-3p175" checked> <i class="sw" style="background:var(--o)"></i>1/8"</label><label><input type="checkbox" id="c-1p5875" checked> <i class="sw" style="background:var(--y)"></i>1/16"</label><label><input type="checkbox" id="c-xray"> x-ray</label><button id="c-reset" type="button">reset</button></div></div>
<div class="plist" id="plist"></div></div>
<div class="pdetail"><div class="pdz" id="pdsvg"></div><div class="pdt" id="pdtext">Select a piece to see its flat pattern at true proportions and where it sits on the robot.</div></div>
</div></section>

<section><aside>Validation<small>phase 12–14</small></aside><div>
<h2>Range of motion with the foam on</h2>
<p>Every pose set from the clearance sweep is re-run with the foam: a padded surface point interferes when its distance to another link is less than its foam thickness plus that link's foam thickness plus 2 mm alignment tolerance. Stock-self-colliding poses are excluded. The recorded envelope (6 066 SONIC ticks) and canonical poses are the acceptance set; the vendor-limit sweeps and pair grids are reported as the theoretical loss.</p>
<div id="romstat" class="find"></div>
<div id="hist" style="margin-top:12px"></div>
<h3 style="font-family:var(--disp);font-size:22px;font-weight:600;margin:16px 0 6px">Single-joint sweeps (others at the recorded stance)</h3>
<div class="tw" id="romtable"></div>
</div></section>

<section><aside>Coverage<small>protection</small></aside><div>
<figure><img src="__IMG_FOAM__" alt="Padded robot, four views"><figcaption>Padded model at the recorded stance (results/model/g1_foam.xml, g1_foam.urdf).</figcaption></figure>
<div class="tw" id="cover"></div>
</div></section>

<section><aside>Mass<small>phase 11</small></aside><div><div id="mass" class="find"></div><div class="tw" id="masstable" style="margin-top:12px"></div></div></section>

<section><aside>Sheets<small>nested · 304.8 × 1498.6 mm</small></aside><div>
<h2>Cut sheets by thickness</h2>
<div class="tabs" id="sheettabs"></div><div class="sheetstat" id="sheetstat"></div><div class="sheetwrap" id="sheetwrap"></div>
<p style="margin-top:10px;font-size:13px;color:var(--ink2)">Print at 100 % / Actual Size — never "Fit to page". Verify the 50 × 50 mm square and the 100 mm ticks on every tiled page. SVG (mm), DXF ($INSUNITS=4), full-scale PDF and tiled Letter/A4 PDFs are in <code>results/patterns/&lt;thickness&gt;/</code>.</p>
</div></section>

<section><aside>Thickness map<small>phase 2–3</small></aside><div>
<figure><img src="__IMG_OP__" alt="Operating-envelope thickness map"><figcaption>Maximum allowable thickness per surface point over the recorded operating envelope + canonical poses (rigid links only; hands tracked separately). Keep-outs in magenta.</figcaption></figure>
<div id="keepouts"></div>
</div></section>

<section><aside>Method<small>reproducible</small></aside><div>
<div class="flow"><b>make all</b>: inventory → shells (8 mm rolling-ball envelope) → swept clearance (corpus · sweeps · 47 pair grids · canonical; stock self-collision filter) → thickness map (exposure ∧ clearance ∧ keep-outs) → <b>wrap</b> (whole-link base at 1/16", stacked top layers where clearance allows, holes notched to the edge, opening seam, mid-surface ARAP flatten, darts, fold lines, halves only when strain demands) → <b>rom</b> (per-pose interference with stacked thickness; soft ≤ 1 mm vs hard) → mass/COM → foam URDF + MJCF → fabrication package → this report</div>
<div class="find" style="margin-top:14px">
<div><b>What is conservative</b><p>Clearance is point-sampled (≤2 mm error, budgeted), the shell bridges concavities under 16 mm, both opposing surfaces are assumed padded, and the 8 mm map radius spreads every recessed clearance to its neighbourhood — panels stop short of seams rather than touching them.</p></div>
<div><b>What is not covered</b><p>Head (LiDAR, cameras), palms, feet and the torso rear band (battery/ports — verify the extent on the robot), plus the mating seams where links nest with less than 4 mm of clearance at some recorded pose — those become cut-outs inside the wraps.</p></div>
<div><b>Known limitations</b><p>Pair grids sample two joints at a time; the recorded corpus is the only many-joint envelope. Seam splitting is by normal clustering — long tubes still split into strips. Foam density is parameterised (180 kg/m³ nominal).</p></div>
</div></div></section>
</div>
<script id="vdata" type="application/json">__DATA__</script>
<script>
(()=>{
const D=JSON.parse(document.getElementById('vdata').textContent);
const P=D.pieces, tot=P.filter(p=>p.layer==='base').reduce((s,p)=>s+p.area,0), byT=t=>P.filter(p=>p.t===t).reduce((s,p)=>s+p.area,0);
const expo=Object.values(D.cover).reduce((s,c)=>s+c.exposed_cm2,0);
const region=Object.values(D.cover).reduce((s,c)=>s+(c.wrap_region_cm2||0),0), base=P.filter(p=>p.layer==='base'), top=P.filter(p=>p.layer==='top'), baseA=base.reduce((s,p)=>s+p.area,0), topA=top.reduce((s,p)=>s+p.area,0);
document.getElementById('meta').innerHTML=`<div>pieces</div><div>${base.length} base wraps (1/16", ${(baseA/1e4).toFixed(2)} m²) + ${top.length} top pieces (${(topA/1e4).toFixed(2)} m²: 1/8" ${top.filter(p=>p.t>2).reduce((s,p)=>s+p.area,0).toFixed(0)} · 1/16" ${top.filter(p=>p.t<2).reduce((s,p)=>s+p.area,0).toFixed(0)} cm²)</div><div>coverage</div><div>${(100*baseA/region).toFixed(0)} % of the ${(region/1e4).toFixed(2)} m² wrappable surface (exposed, not keep-out, not a mating seam)</div><div>mass</div><div>${D.mass.total_g['180']} g at 180 kg/m³ (${D.mass.total_g['120']}–${D.mass.total_g['250']} g over 120–250)</div><div>acceptance</div><div>recorded envelope pass ${(D.rom.corpus.pass_rate*100).toFixed(2)} % · canonical ${(D.rom.canon.pass_rate*100).toFixed(0)} % · vendor grids ${(D.rom.grid.pass_rate*100).toFixed(1)} %</div><div>stock</div><div>${Object.entries(D.stats).map(([k,v])=>k+': '+v.n_sheets+' sheet'+(v.n_sheets>1?'s':'')).join(' · ')}</div><div>date</div><div>2026-08-29</div>`;
const cv=document.getElementById('gl'); const gl=cv.getContext('webgl2',{antialias:true});
const vs=`#version 300 es
in vec3 p; in vec3 p2; in float dd; uniform mat4 mvp,mv; uniform float fold; out vec3 vp;
void main(){float w=0.35; float t=clamp((fold*(1.0+w)-dd)/w,0.0,1.0); t=t*t*(3.0-2.0*t); vec3 q=mix(p2,p*0.0001,t); vp=(mv*vec4(q,1.)).xyz; gl_Position=mvp*vec4(q,1.);}`;
const fs=`#version 300 es
precision highp float; in vec3 vp; uniform vec4 col; out vec4 o; void main(){vec3 n=normalize(cross(dFdx(vp),dFdy(vp))); float d=max(dot(n,normalize(vec3(.3,.5,.8))),0.); float r=max(dot(n,normalize(vec3(-.5,.2,.6))),0.); o=vec4(col.rgb*(0.32+0.58*d+0.18*r),col.a);}`;
function sh(t,s){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);return x;}
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,vs));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,fs));gl.bindAttribLocation(pr,0,'p');gl.bindAttribLocation(pr,1,'p2');gl.bindAttribLocation(pr,2,'dd');gl.linkProgram(pr);gl.useProgram(pr);
const U={mvp:gl.getUniformLocation(pr,'mvp'),mv:gl.getUniformLocation(pr,'mv'),col:gl.getUniformLocation(pr,'col'),fold:gl.getUniformLocation(pr,'fold')};
const dec=s=>{const b=atob(s);const a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;};
const meshes=D.meshes.map(m=>{const f=new Int16Array(dec(m.pos).buffer);const vao=gl.createVertexArray();gl.bindVertexArray(vao);const bo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bo);gl.bufferData(gl.ARRAY_BUFFER,f,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,0,0);gl.disableVertexAttribArray(1);gl.disableVertexAttribArray(2);gl.vertexAttrib1f(2,0.0);
 let c=[0,0,0];for(let i=0;i<f.length;i+=3){c[0]+=f[i];c[1]+=f[i+1];c[2]+=f[i+2];}c=c.map(v=>v/(f.length/3)*0.0001);
 const r={...m,vao,n:f.length/3,c};
 if(m.m3){r.m3=new Int16Array(dec(m.m3).buffer);r.m2=new Int16Array(dec(m.m2).buffer);r.mvao=gl.createVertexArray();gl.bindVertexArray(r.mvao);const b3=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b3);gl.bufferData(gl.ARRAY_BUFFER,r.m3,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,0,0);r.b2=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,r.b2);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(r.m3.length),gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.FLOAT,false,0,0);
  const nv=r.m2.length/2,dist=new Float32Array(nv);let mx=1e-9;for(let i=0;i<nv;i++){dist[i]=Math.hypot(r.m2[2*i],r.m2[2*i+1]);mx=Math.max(mx,dist[i]);}for(let i=0;i<nv;i++)dist[i]/=mx;
  const bd=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bd);gl.bufferData(gl.ARRAY_BUFFER,dist,gl.STATIC_DRAW);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,1,gl.FLOAT,false,0,0);}
 return r;});
let fold=1;
function flatLayout(m){/* flat sheet on the tangent plane at the anchor (touching the robot there), lifted 4 mm, true scale */
 const n=norm(m.an);let x=cross(n,[0,0,1]);if(Math.hypot(...x)<1e-3)x=cross(n,[1,0,0]);x=norm(x);const y=cross(n,x);const o=[m.a3[0]+n[0]*0.004,m.a3[1]+n[1]*0.004,m.a3[2]+n[2]*0.004];
 const out=new Float32Array(m.m3.length);for(let i=0,k=0;i<m.m2.length;i+=2,k+=3){const u=m.m2[i]*0.0001,v=m.m2[i+1]*0.0001;out[k]=o[0]+x[0]*u+y[0]*v;out[k+1]=o[1]+x[1]*u+y[1]*v;out[k+2]=o[2]+x[2]*u+y[2]*v;}
 gl.bindBuffer(gl.ARRAY_BUFFER,m.b2);gl.bufferSubData(gl.ARRAY_BUFFER,0,out);}
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();const hex=h=>{h=h.replace('#','');return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)/255);};
let sel=null;const state={robot:true,'6p35':true,'3p175':true,'1p5875':true,xray:false};const cam={az:2.4,el:0.3,dist:1.7,tgt:[0,0,-0.15]};
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function mul(A,B){const o=new Array(16).fill(0);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[j*4+i]+=A[k*4+i]*B[j*4+k];return o;}
function mat(){const a=cv.clientWidth/cv.clientHeight,f=1/Math.tan(0.45),n=0.05,fa=20;const Pm=[f/a,0,0,0,0,f,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0];
 const eye=[cam.tgt[0]+cam.dist*Math.cos(cam.el)*Math.cos(cam.az),cam.tgt[1]+cam.dist*Math.cos(cam.el)*Math.sin(cam.az),cam.tgt[2]+cam.dist*Math.sin(cam.el)];
 const z=norm(sub(eye,cam.tgt)),x=norm(cross([0,0,1],z)),y=cross(z,x);const V=[x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1];return {mv:V,mvp:mul(Pm,V)};}
function draw(){const dpr=devicePixelRatio||1,w=cv.clientWidth*dpr|0,h=cv.clientHeight*dpr|0;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}gl.viewport(0,0,w,h);
 const bg=hex(css('--panel'));gl.clearColor(bg[0],bg[1],bg[2],1);gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const {mv,mvp}=mat();gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniformMatrix4fv(U.mv,false,mv);gl.uniform1f(U.fold,1);
 const shell=hex(css('--bg')).map(v=>v*0.9),C={6.35:hex(css('--r')),3.175:hex(css('--o')),1.5875:hex(css('--y'))},st=hex(css('--steel'));
 gl.depthMask(true);
 for(const m of meshes){if(m.kind==='foam'){const k=String(m.t).replace('.','p');if(!state[k])continue;
  if(sel===m.name&&m.mvao){flatLayout(m);gl.uniform1f(U.fold,fold);gl.uniform4f(U.col,st[0],st[1],st[2],1);gl.bindVertexArray(m.mvao);gl.drawArrays(gl.TRIANGLES,0,m.mn);gl.uniform1f(U.fold,1);continue;}
  const c=sel===m.name?st:C[m.t];gl.uniform4f(U.col,c[0],c[1],c[2],1);gl.bindVertexArray(m.vao);gl.drawArrays(gl.TRIANGLES,0,m.n);}}
 for(const m of meshes){if(m.kind==='robot'&&state.robot){gl.depthMask(!state.xray);gl.uniform4f(U.col,shell[0],shell[1],shell[2],state.xray?0.22:1);gl.bindVertexArray(m.vao);gl.drawArrays(gl.TRIANGLES,0,m.n);}}
 gl.depthMask(true);}
let drag=null;cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,b:e.button};cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;if(drag.b===2||e.shiftKey){const s=cam.dist*0.0015;cam.tgt[0]+=dx*Math.sin(cam.az)*s;cam.tgt[1]-=dx*Math.cos(cam.az)*s;cam.tgt[2]+=dy*s;}else{cam.az-=dx*0.008;cam.el=Math.max(-1.5,Math.min(1.5,cam.el+dy*0.008));}draw();});
cv.addEventListener('pointerup',()=>drag=null);cv.addEventListener('contextmenu',e=>e.preventDefault());cv.addEventListener('wheel',e=>{e.preventDefault();cam.dist=Math.max(0.25,Math.min(6,cam.dist*Math.exp(e.deltaY*0.0012)));draw();},{passive:false});
for(const k of ['robot','6p35','3p175','1p5875','xray'])document.getElementById('c-'+k).addEventListener('change',e=>{state[k]=e.target.checked;draw();});
document.getElementById('c-reset').addEventListener('click',()=>{Object.assign(cam,{az:2.4,el:0.3,dist:1.7,tgt:[0,0,-0.15]});sel=null;fold=1;document.getElementById('fold').value=1;draw();});
document.getElementById('fold').addEventListener('input',e=>{fold=+e.target.value;draw();});
let anim=null;function playFold(){if(anim)cancelAnimationFrame(anim);const t0=performance.now();fold=0;const step=t=>{fold=Math.min(1,(t-t0)/2500);document.getElementById('fold').value=fold;draw();if(fold<1)anim=requestAnimationFrame(step);};anim=requestAnimationFrame(step);}
document.getElementById('play').addEventListener('click',playFold);
const pl=document.getElementById('plist'),pd=document.getElementById('pdsvg'),pt=document.getElementById('pdtext');const groups={};for(const p of P)(groups[p.link]??=[]).push(p);
for(const [link,ps] of Object.entries(groups)){const h=document.createElement('div');h.className='ph';h.textContent=link.replace('_link','').replaceAll('_',' ')+' · '+ps.length+' · '+ps.reduce((s,p)=>s+p.area,0).toFixed(0)+' cm²';pl.appendChild(h);
 for(const p of ps){const b=document.createElement('button');b.className='pl';b.type='button';b.innerHTML=`<span class="dot" style="background:var(${p.t>5?'--r':(p.t>2?'--o':'--y')})"></span><span><b>${p.id}</b><br><small>${p.area.toFixed(0)} cm² · rms ${p.rms}% · ${p.darts} darts</small></span><small>${p.bbox[0].toFixed(0)}×${p.bbox[1].toFixed(0)}</small>`;b.addEventListener('click',()=>select(p,b));pl.appendChild(b);}}
function select(p,b){sel=p.id;[...pl.querySelectorAll('.pl')].forEach(x=>x.classList.toggle('on',x===b));const m=meshes.find(x=>x.name===p.id);if(m){cam.tgt=[...m.c];cam.dist=0.75;}playFold();
 const o=D.outlines[p.id];if(!o){pd.innerHTML='';pt.innerHTML='<b>'+p.id+'</b>no outline';return;}const pth=pts=>'M'+pts.map(q=>q[0].toFixed(1)+','+q[1].toFixed(1)).join('L')+'Z';
 pd.innerHTML=`<svg viewBox="-6 -6 ${o.w+12} ${o.h+14}" xmlns="http://www.w3.org/2000/svg"><path d="${pth(o.ext)}" fill="var(${p.t>5?'--r':(p.t>2?'--o':'--y')})" fill-opacity=".3" stroke="var(--ink)" stroke-width=".8"/>${o.holes.map(h=>`<path d="${pth(h)}" fill="var(--panel)" stroke="var(--r)" stroke-width=".8"/>`).join('')}<line x1="0" y1="${o.h+3}" x2="50" y2="${o.h+3}" stroke="var(--ink)" stroke-width=".8"/><text x="0" y="${o.h+6}" font-size="3" font-family="IBM Plex Mono" fill="var(--ink2)">50 mm</text></svg>`;
 pt.innerHTML=`<b>${p.id}</b><table><tr><td>link</td><td>${p.link} (${p.side})</td></tr><tr><td>thickness</td><td>${p.t} mm</td></tr><tr><td>area</td><td>${p.area.toFixed(1)} cm² · ${p.vol.toFixed(1)} cm³ · ${p.mass_g?p.mass_g.toFixed(1):'–'} g</td></tr><tr><td>flat bbox</td><td>${p.bbox[0].toFixed(1)} × ${p.bbox[1].toFixed(1)} mm</td></tr><tr><td>strain</td><td>p98 ${p.stretch} % · rms ${p.rms} % · ${p.cls==='installable'?'<span class="cls cls-minor">installable</span>':'<span class="cls cls-moderate">check</span>'}</td></tr><tr><td>construction</td><td>${p.layer==='top'?'TOP layer — stacks on the base':'BASE layer'} · ${p.seam?'opening seam on the hidden side · ':''}${p.darts} relief darts · ${p.folds} fold lines</td></tr></table>`;}
// ROM
const R=D.rom;const rs=document.getElementById('romstat');const f=(s,n)=>`<div><b>${n}</b><p>${s.foam_violations} of ${s.stock_ok_poses} stock-valid poses interfere · pass ${(s.pass_rate*100).toFixed(2)} % · max ${s.max_pen_mm} mm${s.blame.length?' · blame '+s.blame.slice(0,3).map(b=>b[0]+' ('+b[1]+')').join(', '):''}</p></div>`;
rs.innerHTML=f(R.corpus,'Recorded envelope')+f(R.canon,'Canonical poses')+f(R.grid,'Vendor-limit pair grids')+f(R.sweep,'Vendor-limit single sweeps');
if(D.hist.length){document.getElementById('hist').innerHTML='<div class="tw"><table><thead><tr><th>round</th><th>extra setback</th><th>pads</th><th>padded cm²</th><th>corpus pass</th><th>canon pass</th><th>grid pass</th><th>max op pen</th></tr></thead><tbody>'+D.hist.map(h=>`<tr><td>${h.round}</td><td>${Object.entries(h.extra_setback_mm).map(([k,v])=>k.replace('_link','')+' +'+v.toFixed(0)+' mm').join(', ')||'–'}</td><td>${h.pads}</td><td>${(+h.padded_cm2).toFixed(0)}</td><td>${(h.corpus*100).toFixed(2)} %</td><td>${(h.canon*100).toFixed(0)} %</td><td>${(h.grid*100).toFixed(1)} %</td><td>${h.max_pen_op_mm} mm</td></tr>`).join('')+'</tbody></table></div>';}
document.getElementById('romtable').innerHTML='<table><thead><tr><th>joint</th><th>vendor</th><th>stock-free</th><th>with foam</th><th>lost °</th><th>cause</th></tr></thead><tbody>'+R.single_joint.map(r=>`<tr><td>${r.joint.replace('_joint','')}</td><td class="dim">${r.vendor_min} … ${r.vendor_max}</td><td>${r.stock_min} … ${r.stock_max}</td><td>${r.foam_min} … ${r.foam_max}</td><td><span class="${r.lost_deg<=0?'ok':(r.lost_deg<10?'warn':'bad')}">${r.lost_deg}</span></td><td class="dim">${r.cause.slice(0,2).map(c=>c[0]+' '+c[1]+' vs '+(c[2]||'').replace('_link','')+' ('+c[3]+' mm)').join('; ')}</td></tr>`).join('')+'</tbody></table>';
// coverage
let C='<table><thead><tr><th>link</th><th>exposed cm²</th><th>keep-out</th><th>map allows</th><th>padded</th><th>1/4"</th><th>1/8"</th><th>1/16"</th><th>pads</th><th>coverage</th></tr></thead><tbody>';
for(const [l,c] of Object.entries(D.cover)){if(c.exposed_cm2<1)continue;C+=`<tr><td>${l.replace('_link','')}</td><td>${c.exposed_cm2.toFixed(0)}</td><td>${(c.keepout_cm2||0).toFixed(0)}</td><td>${(c.map_paddable_cm2||0).toFixed(0)}</td><td>${c.padded_cm2.toFixed(0)}</td><td>${c.by_t['6.35'].toFixed(0)}</td><td>${c.by_t['3.175'].toFixed(0)}</td><td>${c.by_t['1.5875'].toFixed(0)}</td><td>${c.n_pads}</td><td>${c.exposed_cm2?(100*c.padded_cm2/c.exposed_cm2).toFixed(0):'–'} %</td></tr>`;}
document.getElementById('cover').innerHTML=C+'</tbody></table>';
const Mm=D.mass;document.getElementById('mass').innerHTML=`<div><b>Total</b><p>${Mm.total_g['180']} g at 180 kg/m³ · ${Mm.total_g['120']} g at 120 · ${Mm.total_g['250']} g at 250</p></div><div><b>By thickness</b><p>${Object.entries(Mm.by_thickness).map(([k,v])=>k+' mm: '+v+' g').join(' · ')}</p></div><div><b>Left / right</b><p>L ${Mm.by_side.L||0} g · R ${Mm.by_side.R||0} g · centre ${Mm.by_side.C||0} g · imbalance ${Mm.left_right_imbalance_g} g</p></div><div><b>COM shift</b><p>robot ${Mm.robot_mass_kg} kg; whole-body COM moves ${Mm.com_shift_mm.map(v=>v.toFixed(2)).join(' / ')} mm (x/y/z) with foam at 180 kg/m³</p></div>`;
document.getElementById('masstable').innerHTML='<table><thead><tr><th>link</th><th>foam g (180)</th></tr></thead><tbody>'+Object.entries(Mm.by_link).map(([k,v])=>`<tr><td>${k.replace('_link','')}</td><td>${v}</td></tr>`).join('')+'</tbody></table>';
// sheets
const tabs=document.getElementById('sheettabs'),sw=document.getElementById('sheetwrap'),ss=document.getElementById('sheetstat');const keys=[];for(const t in D.sheets)D.sheets[t].forEach((_,i)=>keys.push([t,i]));
keys.forEach(([t,i],k)=>{const b=document.createElement('button');b.className='tab'+(k===0?' on':'');b.type='button';b.textContent=t.replace('p','.').replace('mm',' mm')+' · sheet '+(i+1);b.addEventListener('click',()=>show(t,i,b));tabs.appendChild(b);});
function show(t,i,b){sw.innerHTML=D.sheets[t][i];const s=D.stats[t];ss.textContent=`${t}: ${s.n_sheets} sheet(s) · foam ${(s.total_foam_area_mm2/100).toFixed(0)} cm² · ${(s.utilization*100).toFixed(1)} % utilisation · ${s.linear_stock_mm.toFixed(0)} mm of 12"×59" stock`;[...tabs.children].forEach(x=>x.classList.toggle('on',x===b));}
if(keys.length)show(keys[0][0],keys[0][1],tabs.children[0]);
document.getElementById('keepouts').innerHTML='<div class="tw"><table><thead><tr><th>link</th><th>why</th></tr></thead><tbody>'+D.keepouts.map(k=>`<tr><td>${k.link.replace('_link','')}</td><td style="white-space:normal">${k.why}</td></tr>`).join('')+'</tbody></table></div>';
window.__viewer={cam,meshes,select,draw,state};new ResizeObserver(draw).observe(cv);matchMedia('(prefers-color-scheme: dark)').addEventListener('change',draw);draw();
})();
</script>'''

if __name__ == "__main__":
    build()
