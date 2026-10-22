suite2p post-processing: ΔF/F pipeline

dff_pipeline.py takes the raw output of suite2p, removes neuropil contamination, converts each cell's trace to ΔF/F, drops unusable cells, saves the results, and makes sanity-check and presentation figures.

Dataset
	
Microscope	Diesel2P (ScanImage)
Indicator / line	Thy1-GCaMP6s mice
Image size	1024 × 1024 pixels, 16-bit
Frames	10,923 (1 channel, 1 plane)
Frame rate	15.17 Hz (about 720 s)
ROI detection	suite2p with Cellpose
Cells after manual curation	1,012
Cells after baseline filter	1,009
Behavior	Animal repeats walking for 6 s, then pausing for 4 s

Requirements
Python environment with numpy, scipy and matplotlib (the suite2p conda environment has them)
The suite2p output folder (plane0), with these files in it:
F.npy: raw fluorescence, one row per ROI and one column per frame
Fneu.npy: neuropil fluorescence, same shape
iscell.npy: cell labels (column 0: 1 = cell, 0 = not a cell, including edits made in the GUI; column 1: classifier probability)
To copy results to a local folder (last block of the script), stat.npy, ops.npy and spks.npy must also be in plane0

How to run
Plug in the external drive that holds the suite2p output.
Open dff_pipeline.py and check the settings at the top, in particular the path p (it must end in /).
In Terminal:
   conda activate suite2p
   python dff_pipeline.py
Four figures open at the end. The script pauses until you close them.

Settings (top of the script)
Setting	Value	Meaning
p	/Volumes/Seagate/2p results/suite2p/plane0/	Folder with the suite2p output
fs	15.17	Frame rate in Hz (confirmed)
neuropil_coef	0.5	Fraction of the neuropil trace subtracted from each cell
smooth_frames	15	Moving-average width (about 1 s) used only when estimating the baseline
baseline_percentile	20	Percentile used as the baseline F0
baseline_window_s	60	Length of the rolling baseline window, in seconds
min_f0	20	Cells with a median baseline below this are removed

What the script does
Load F, Fneu and iscell, and keep only ROIs labeled as cells.
Neuropil correction: Fc = F − neuropil_coef × Fneu, per cell and per frame.
Baseline: smooth Fc with a 15-frame moving average, then take a rolling 20th percentile over a 60 s window to get F0 for every cell and time point.
ΔF/F: (Fc − F0) / F0, using the unsmoothed Fc.
Remove cells whose median F0 is below min_f0. ΔF/F divides by F0, so a near-zero baseline gives unstable values.
Save ΔF/F and the suite2p ROI number for each row.
Plot sanity checks and two presentation figures.
Copy key files to a local folder and record the settings used.
Outputs

Saved in the suite2p plane0 folder:

File	Contents
dff_coef0.5.npy	ΔF/F array, cells × frames (the coefficient is part of the file name)
dff_cell_idx.npy	suite2p ROI number for each row of the ΔF/F array
random_cells.png	Stacked traces of 10 randomly chosen cells (fixed seed, labeled with ROI numbers)
heatmap_all_cells.png	ΔF/F of all cells, sorted by activity

The last block copies these, plus iscell.npy, stat.npy, ops.npy, F.npy, Fneu.npy and spks.npy, into ~/Documents/2p_results (change local_dir to move it) and writes analysis_settings.txt listing the settings used. The large files (the raw tif and suite2p's registered movie data.bin) are not copied.
