"""Pose sets: recorded operating envelope (SONIC corpus), vendor-limit sweeps, multi-joint grids, canonical poses."""
from __future__ import annotations
import os, glob, numpy as np
from . import assets as A

CHAIN_PAIRS = [  # joint pairs swept jointly (11x11 grids over full limits)
    ("hip_pitch", "hip_roll"), ("hip_pitch", "knee"), ("hip_roll", "hip_yaw"), ("hip_yaw", "knee"),
    ("knee", "ankle_pitch"), ("hip_pitch", "ankle_pitch"),
    ("shoulder_pitch", "shoulder_roll"), ("shoulder_roll", "shoulder_yaw"), ("shoulder_yaw", "elbow"),
    ("shoulder_pitch", "elbow"), ("shoulder_roll", "elbow"), ("elbow", "wrist_roll"), ("elbow", "wrist_pitch"),
    ("wrist_pitch", "wrist_yaw"),
]
WAIST_PAIRS = [("waist_yaw", "waist_pitch"), ("waist_roll", "waist_pitch"), ("waist_yaw", "waist_roll")]
CROSS_PAIRS = [  # across chains
    ("waist_pitch", "left_hip_pitch"), ("waist_roll", "left_hip_roll"), ("waist_yaw", "left_shoulder_pitch"),
    ("left_shoulder_pitch", "left_hip_pitch"), ("left_elbow", "left_hip_pitch"), ("left_shoulder_roll", "waist_roll"),
    ("left_hip_roll", "right_hip_roll"), ("left_hip_yaw", "right_hip_yaw"), ("left_hip_pitch", "right_hip_pitch"),
]


def limits():
    u = A.urdf()
    return {j: (u["joints"][j]["lower"], u["joints"][j]["upper"]) for j in A.body_joints()}


def corpus(stride=None, target=6000):
    files = sorted(glob.glob(os.path.join(A.CORPUS, "**/*.csv"), recursive=True))
    rows = []
    for f in files:
        if os.path.getsize(f) == 0:
            continue
        hdr = open(f).readline().strip().split(",")
        cols = [i for i, h in enumerate(hdr) if h.startswith("q_")]
        assert len(cols) == 29, f"{f}: expected 29 q_ columns"
        rows.append(np.loadtxt(f, delimiter=",", skiprows=1, usecols=cols))
    q = np.concatenate(rows)
    stride = stride or max(1, len(q) // target)
    return q[::stride], len(q)


def stance():
    """Nominal standing pose = per-joint median of the recorded corpus."""
    q, _ = corpus(target=20000)
    return np.median(q, axis=0)


def sweeps(base, n=21):
    names = A.body_joints(); lim = limits(); out, tags = [], []
    for i, j in enumerate(names):
        for v in np.linspace(lim[j][0], lim[j][1], n):
            q = base.copy(); q[i] = v; out.append(q); tags.append(f"sweep:{j}={np.degrees(v):.0f}")
    return np.array(out), tags


def grids(base, n=11):
    names = A.body_joints(); lim = limits(); idx = {j: i for i, j in enumerate(names)}; out, tags = [], []
    pairs = []
    for side in ("left", "right"):
        pairs += [(f"{side}_{a}_joint", f"{side}_{b}_joint") for a, b in CHAIN_PAIRS]
    pairs += [(f"{a}_joint", f"{b}_joint") for a, b in WAIST_PAIRS]
    pairs += [(f"{a}_joint", f"{b}_joint") for a, b in CROSS_PAIRS]
    pairs += [(a.replace("left", "right"), b.replace("left", "right")) for a, b in pairs if "left" in a and "left" in b and not ("right" in a or "right" in b)]
    pairs = sorted(set(pairs))
    for a, b in pairs:
        for va in np.linspace(lim[a][0], lim[a][1], n):
            for vb in np.linspace(lim[b][0], lim[b][1], n):
                q = base.copy(); q[idx[a]] = va; q[idx[b]] = vb; out.append(q)
                tags.append(f"grid:{a}={np.degrees(va):.0f},{b}={np.degrees(vb):.0f}")
    return np.array(out), tags


def canonical(base):
    """Whole-body representative poses (deg). Missing joints keep the stance value."""
    d = lambda **kw: {k + "_joint": np.radians(v) for k, v in kw.items()}
    P = {
        "deep_squat": d(left_hip_pitch=-120, right_hip_pitch=-120, left_knee=150, right_knee=150, left_ankle_pitch=-40, right_ankle_pitch=-40),
        "crouch": d(left_hip_pitch=-80, right_hip_pitch=-80, left_knee=110, right_knee=110, left_ankle_pitch=-30, right_ankle_pitch=-30),
        "knees_together": d(left_hip_roll=-12, right_hip_roll=12),
        "wide_stance": d(left_hip_roll=45, right_hip_roll=-45),
        "arms_crossed": d(left_shoulder_pitch=-60, right_shoulder_pitch=-60, left_shoulder_roll=-35, right_shoulder_roll=35, left_elbow=100, right_elbow=100),
        "arms_down_tight": d(left_shoulder_pitch=0, right_shoulder_pitch=0, left_shoulder_roll=-6, right_shoulder_roll=6, left_elbow=0, right_elbow=0),
        "hands_on_thighs": d(left_shoulder_pitch=-10, right_shoulder_pitch=-10, left_shoulder_roll=8, right_shoulder_roll=-8, left_elbow=20, right_elbow=20),
        "elbows_full_flex": d(left_elbow=120, right_elbow=120, left_shoulder_pitch=-30, right_shoulder_pitch=-30),
        "arms_up": d(left_shoulder_pitch=-150, right_shoulder_pitch=-150, left_shoulder_roll=15, right_shoulder_roll=-15),
        "arms_back": d(left_shoulder_pitch=90, right_shoulder_pitch=90),
        "waist_twist_L": d(waist_yaw=90), "waist_twist_R": d(waist_yaw=-90),
        "waist_bend_fwd": d(waist_pitch=30), "waist_bend_side": d(waist_roll=30),
        "high_knee_L": d(left_hip_pitch=-110, left_knee=140), "high_knee_R": d(right_hip_pitch=-110, right_knee=140),
        "kick_back_L": d(left_hip_pitch=60, left_knee=100),
        "elbow_to_hip": d(left_shoulder_pitch=10, left_shoulder_roll=-20, left_elbow=100, waist_roll=-25, waist_pitch=20),
        "reach_across": d(left_shoulder_pitch=-80, left_shoulder_roll=-80, left_elbow=90, waist_yaw=-40),
        "bow_squat": d(waist_pitch=30, left_hip_pitch=-100, right_hip_pitch=-100, left_knee=130, right_knee=130, left_shoulder_pitch=-40, right_shoulder_pitch=-40, left_elbow=90, right_elbow=90),
    }
    names = A.body_joints(); lim = limits(); out, tags = [], []
    for k, v in P.items():
        q = base.copy()
        for j, val in v.items():
            q[names.index(j)] = np.clip(val, *lim[j])
        out.append(q); tags.append("canon:" + k)
    return np.array(out), tags


def all_sets(corpus_target=6000):
    base = stance()
    qc, ntot = corpus(target=corpus_target)
    qs, ts = sweeps(base); qg, tg = grids(base); qk, tk = canonical(base)
    return dict(stance=base, corpus=(qc, [f"corpus:{i}" for i in range(len(qc))], ntot),
                sweep=(qs, ts), grid=(qg, tg), canon=(qk, tk))
