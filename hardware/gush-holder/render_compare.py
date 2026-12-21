"""Side-by-side render: the Handy holder next to the current Gush holder (with a pod stand-in).

Run from the repo root: python hardware/gush-holder/render_compare.py <gush.stl> <pod.stl> <handy.stl> <out.png>
(export the pod stand-in from the .blend's hidden "GushStandIn" object first).
"""
import sys, struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def load(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    a = np.frombuffer(data[84:84 + n*50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)

gush, pod, handy, out = sys.argv[1:5]
sets = [("Handy holder (printed)", [(load(handy), "#5dade2")]),
        ("Gush 2 holder, current", [(load(gush), "#5dade2"), (load(pod), "#f5b041")])]
fig = plt.figure(figsize=(14, 9))
for col, (title, parts) in enumerate(sets):
    allv = np.concatenate([p for p, _ in parts]).reshape(-1, 3)
    mn, mx = allv.min(0), allv.max(0); c, r = (mn + mx)/2, 75
    for row, (el, az) in enumerate([(25, -55), (0, 0)]):
        ax = fig.add_subplot(2, 2, row*2 + col + 1, projection="3d")
        for tri, colr in parts:
            ax.add_collection3d(Poly3DCollection(tri, facecolor=colr, edgecolor="#1b2631", linewidth=0.02))
        ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(0, 2*r)
        ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
        if row == 0:
            ax.set_title(title, fontsize=13)
plt.tight_layout(); plt.savefig(out, dpi=80)
