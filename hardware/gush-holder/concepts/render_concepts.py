"""Render the four concepts (holder blue, pod orange) in a 2x4 grid: iso and side view each."""
import sys, os, struct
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

d = sys.argv[1]
names = [("A_upright_cup", "A  Upright cup"), ("B_adjustable_angle", "B  Adjustable angle"),
         ("C_lap_saddle", "C  Lap saddle"), ("D_ring_post", "D  Ring on a post")]
fig = plt.figure(figsize=(16, 8.5))
for i, (f, title) in enumerate(names):
    h, p = load(os.path.join(d, f + ".stl")), load(os.path.join(d, f + "_pod.stl"))
    allv = np.concatenate([h, p]).reshape(-1, 3)
    mn, mx = allv.min(0), allv.max(0); c, r = (mn + mx)/2, (mx - mn).max()/2
    hs = h.reshape(-1, 3); size = hs.max(0) - hs.min(0)
    for row, (el, az, lab) in enumerate([(22, -50, "iso"), (0, 0, "side")]):
        ax = fig.add_subplot(2, 4, row*4 + i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(h, facecolor="#5dade2", edgecolor="#1b4f72", linewidth=0.03))
        ax.add_collection3d(Poly3DCollection(p, facecolor="#f5b041", edgecolor="#9c640c", linewidth=0.03, alpha=0.9))
        ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(0, 2*r)
        ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
        if row == 0:
            ax.set_title(f"{title}\nholder {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm", fontsize=12)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=85)
