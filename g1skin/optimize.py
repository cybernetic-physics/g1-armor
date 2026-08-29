"""Phase 14: iterate panel set ↔ ROM validation. Pads blamed for interference in the operating envelope (corpus/canon)
get an extra edge setback on their link (+2 mm per round); re-panelize that link, re-validate. Stops when the operating
envelope passes or after max_rounds. Grid/sweep (vendor-limit) losses are reported, not chased."""
from __future__ import annotations
import os, json, shutil, numpy as np
from . import assets as A, panelize as PZ, rom as R

MAX_ROUNDS = 3


def run(max_rounds=MAX_ROUNDS):
    hist = []; extra = {}
    fm = np.load(os.path.join(A.OUT, "thickness", "face_maps.npz"))
    for rnd in range(max_rounds + 1):
        pads, cover = PZ.run(extra_setback=extra); PZ.write(pads, cover)
        summ = R.run(out=os.path.join(A.OUT, "rom", f"round{rnd}"))
        op_bad = summ["corpus"]["foam_violations"] + summ["canon"]["foam_violations"]
        hist.append(dict(round=rnd, extra_setback_mm={k: v * 1e3 for k, v in extra.items()}, pads=len(pads), padded_cm2=round(sum(p["area_cm2"] for p in pads), 1),
                         corpus=summ["corpus"]["pass_rate"], canon=summ["canon"]["pass_rate"], grid=summ["grid"]["pass_rate"], max_pen_op_mm=max(summ["corpus"]["max_pen_mm"], summ["canon"]["max_pen_mm"])))
        print(hist[-1], flush=True)
        if op_bad == 0 or rnd == max_rounds:
            break
        for s in ("corpus", "canon"):
            for pad, n in summ[s]["blame"]:
                link = next((p["link"] for p in pads if p["id"] == pad), None)
                if link: extra[link] = extra.get(link, 0.0) + 0.002
    json.dump(hist, open(os.path.join(A.OUT, "rom", "optimize_history.json"), "w"), indent=1)
    shutil.copy(os.path.join(A.OUT, "rom", f"round{len(hist) - 1}", "rom_summary.json"), os.path.join(A.OUT, "rom", "rom_summary.json"))
    shutil.copy(os.path.join(A.OUT, "rom", f"round{len(hist) - 1}", "rom_table.md"), os.path.join(A.OUT, "rom", "rom_table.md"))
    PZ.fabrication(pads)
    return hist


if __name__ == "__main__":
    run()
