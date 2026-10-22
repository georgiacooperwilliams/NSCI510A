import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import percentile_filter, uniform_filter1d

p = "/Volumes/Seagate/2p results/suite2p/plane0/"   # keep the trailing slash
fs = 15.0
win = int(60 * fs)

# ======================================================================
# A) Check ROI detection: image size, frame count, ROI locations
#    (used when ROIs landed on dark background instead of cells)
# ======================================================================
ops = np.load(p + "ops.npy", allow_pickle=True).item()
stat = np.load(p + "stat.npy", allow_pickle=True)
iscell = np.load(p + "iscell.npy")

print("Ly, Lx:", ops["Ly"], ops["Lx"])
print("n frames:", ops["nframes"], " fs:", ops["fs"], " diameter:", ops.get("diameter"))
meds = np.array([s["med"] for s in stat])
print("ROI y range:", meds[:, 0].min(), meds[:, 0].max())
print("ROI x range:", meds[:, 1].min(), meds[:, 1].max())
print("cells:", int(iscell[:, 0].sum()), " total:", len(stat))

m = ops["meanImg"]
print("meanImg min/max/percentiles:", m.min(), m.max(), np.percentile(m, [1, 50, 99]))

plt.figure()
plt.imshow(m, cmap="gray", vmax=np.percentile(m, 99.5))
plt.scatter(meds[:, 1], meds[:, 0], s=2, c="r")
plt.title("ROI centers over mean image")

# ======================================================================
# B) Check the baseline: why dF/F peaks were so large
#    (neuropil was a large share of raw fluorescence)
# ======================================================================
F = np.load(p + "F.npy")
Fneu = np.load(p + "Fneu.npy")
cells = iscell[:, 0].astype(bool)

print("median raw F, first 3 cells:", np.median(F[cells], axis=1)[:3])
print("median Fneu, first 3 cells:", np.median(Fneu[cells], axis=1)[:3])

# ======================================================================
# C) Compare neuropil coefficients on the first 100 cells
# ======================================================================
n = 100
Fr = F[cells][:n]
Fn = Fneu[cells][:n]

for coef in [0.3, 0.5, 0.7]:
    Fc = Fr - coef * Fn
    Fs = uniform_filter1d(Fc, size=15, axis=1)
    F0 = percentile_filter(Fs, 20, size=(1, win), mode="nearest")
    d = (Fc - F0) / F0
    print(coef,
          "median F0:", np.median(F0),
          "cells with F0<20:", (np.median(F0, axis=1) < 20).sum(),
          "peak dF/F (5/50/95):", np.percentile(d.max(axis=1), [5, 50, 95]))

plt.show()
