# A Python Pipeline to Align 2-photon Imaging Data to Treadmill-Based Behavioural Data

Python pipeline that turns Suite2p output from a two-photon calcium-imaging session into motor-aligned responses, response reliability, trial-to-trial stability and cell clusters.

**Data:** https://demo.borealisdata.ca/dataverse/nsci510agc | **Code:** https://github.com/georgiacooperwilliams/NSCI510A | **Data license:** CC0

## 1. Overview

The notebook `suite2p_full_pipeline_v1.ipynb` analyses one two-photon calcium-imaging session (head-fixed Thy1-GCaMP6s mouse, dorsal hippocampus) recorded while a treadmill ran on a repeating 20 second cycle over 33 trials (4s acceleration, 6s on at stable speed, 4s deceleration, 6s off). Starting from the output of [Suite2p](https://github.com/MouseLand/suite2p), it:

1. computes neuropil-corrected, baseline-normalised dF/F for the cells that were curated in Suite2p;
2. merges the motor event log with the camera frame log and pairs the result with the imaging frames;
3. extracts dF/F around every motor start and every motor stop;
4. summarises each cell: its response over the motor cycle, trial-by-trial reliability, stability of its response across trials, and its cluster;

Suite2p itself (registration, cell detection, manual curation) is run beforehand in its own GUI. This repository starts from its output files. Toy Suite2P output files are available in the Dataverse.

The cleaning and analysis steps are additionally broken down into two separate scripts that can be found in this Github. The first script is called `suite2p_cleaning_v1.ipynb` and second script is called `suite2p_analysis_v1.ipynb`.

## 2. The datasets

### 2.1 What was recorded

The data originally used to create this script came from one 12 minute imaging session, containing 33 trials during which mouse walks on a treadmill which changes in speed and status. The key attributes of the original dataset are:

Subject: Mouse, Thy1-GCaMP6s transgenic
Brain region: CA1 and subiculum subregions of the hippocampus
Movie: 1024 x 1024 pixels, 16-bit signed integer, uncompressed multipage TIFF, 1 channel, 1 plane, **10,923 frames**
Frame rate: 15.17 Hz
Behaviour: head-fixed on a treadmill driven by a motor; **33 trials**, each with the motor following a 20s cycle (4s acceleration, 6s on, 4s deceleration, 6s off)
Cells: Suite2p detected ROIs; **1,012** were curated as cells, **1,009** remain after the baseline-quality filter

### 2.2 Input files used by the code

| File | Format | Content |
|---|---|---|
| `camera_data_v1.csv` | csv | one row per camera frame: `unix_ts` (Unix time, s; **used**), `iso_ts` (UTC), `monotonic_ts_ns`, `v4l2_ts_us`, `frame_number`. Row 0 is a start-up frame. |
| `motor_data_v1.csv` | csv | motor **event log** (changes only): `unix_timestamp` (**used**), `iso_timestamp` (local time), `trial_number` (0 for `experiment_start`, 1-last trial number for trials), `event`. 1 `experiment_start`, 1 `motor_start` per trial, 1 `motor_stop` per trial, 1 `experiment_finish`. |
| `suite2p/plane0/F.npy` | NumPy, (n_ROIs x n_frames) | raw fluorescence of every ROI |
| `suite2p/plane0/Fneu.npy` | NumPy, (n_ROIs x n_frames) | neuropil fluorescence of every ROI |
| `suite2p/plane0/iscell.npy` | NumPy, (n_ROIs x 2) | column 0: 1 = curated as a cell, 0 = not (manual curation); column 1: Suite2p classifier probability |
| `suite2p/plane0/ops.npy` | NumPy pickled dict | Suite2p settings and results; the code reads only `xoff` and `yoff` (rigid motion per frame) for a quality-control plot |
| `suite2p/plane0/stat.npy`, `spks.npy` | NumPy | ROI footprints and Suite2p's deconvolved activity; deposited, but **not read** by the notebook |

Camera and motor timestamps are on one clock (a unique timestamp), which is used to align the imaging and behavioural data.

### 2.3 How to get the data

Download the dataset from the Dataverse. For the analysis you need only the two logs and the mock Suite2p output files. The raw movie is needed only to re-run Suite2p.

## 3. Repository organization and naming conventions

### 3.1 Github organization
README.md: this file
#### folder: suite2p_pipeline - contains all Github contents except the README. All folders discussed below are housed within this folder.
subfolder: final_scripts - contains the final version of all three scripts: the full pipeline, the cleaning-only script, and the analysis-only script

subfolder: archived_scripts - contains interim versions of the final script

subfolder: raw_data - contains some of the raw data used for the initial development of this pipeline. Importantly, permission to use the raw data was provided on the basis that it not be shared with others, and so most of the raw data files are not included in this Github. However, the camera (camera_data_v1) and motor csv (motor_data_v1) files are provided so that individuals can see the structure of the data.

subfolder: toy_data - contains synthetic data created so that users can run the pipeline themselves, including a camera data file, motor data file, and suite2p folder with synthetic suite2p output. A synthetic 2-photon imaging video was also created and can be run through Suite2P. This video can be found in the Dataverse linked above.

subfolder: toy_results - contains analysis results for the toy data set provided. Divided into four folders for each step of the analysis: cleaning_and_preprocessing, population_and_cell, reliability, clustering. 

The notebook is organised in numbered sections, each a markdown heading followed by one code cell: imports, CONFIG, small helpers, computations, run the computations, then a series of plot cells.

### 3.2 File naming conventions

Files and folders are named using the snake_case convention, where each word is separated by an underscore. At the end of each file name is either the version number (i.e. example_v1) or the date, following the YYYYMMDD format (i.e. example_20261129). File names with a version number indicate that the file is a final product. File names with a date indicate that the file is still in development. The only exception to this are the Suite2P output files, which follow the snake_case convention but do not have a version number of date at the end.

### 3.3 Where outputs go

By default everything is written next to the Suite2p data, not in the repository. Change `output_dir` in `Config` to write elsewhere.

### 3.4 Units and conventions

Time in seconds; Unix timestamps are seconds since 1970-01-01 UTC. dF/F is a fraction (1.0 = 100% above baseline). Frame numbers (`tif_frame`) are 0-based. In peri-event arrays, time 0 is the first imaging frame on which the event appears in the merged table.

## 4. Languages, packages and versions

**Language:** Python **3.15.2** ([python.org](https://www.python.org/)), run in a Jupyter notebook (VS Code).

| Package | Version used | Used for | Link |
|---|---|---|---|
| NumPy | 2.5.5 | arrays | https://numpy.org/ |
| SciPy | 1.18.1 | rolling filters, Spearman correlation | https://scipy.org/ |
| Matplotlib | 3.11.2 | figures and pdfs | https://matplotlib.org/ |
| scikit-learn | 1.9.1 | PCA, nearest-neighbour graph, feature scaling | https://scikit-learn.org/ |
| umap-learn | 0.6.0 | UMAP embedding | https://umap-learn.readthedocs.io/ |
| python-igraph | 1.0.0 | graph object for clustering | https://python.igraph.org/ |
| leidenalg | 0.12.0 | Leiden community detection | https://github.com/vtraag/leidenalg |
| Suite2p | 1.1.0 | cell detection; run once, before this code (not imported by the notebook) | https://github.com/MouseLand/suite2p |
| Cellpose | 4.2.1.1 | segmentation inside Suite2p | https://github.com/MouseLand/cellpose |

Besides these, only the standard library is used (`csv`, `json`, `os`, `dataclasses`, `pathlib`).

## 5. Steps for installation and replication

1.	Download the synthetic sample data from the Dataverse dataset named “Toy Data Files”. Keep the TIFF movie, motor_data_v1.csv, camera_data_v1.csv, and Suite2p output files together in an accessible local project directory.
2.	Clone or download the GitHub repository: https://github.com/georgiacooperwilliams/NSCI510A. Open suite2p_full_pipeline_v1.ipynb in JupyterLab, Jupyter Notebook, or another compatible notebook interface.
**If starting from the 2-photon imaging movie file**
3. Install Suite2p following its official installation instructions: https://suite2p.readthedocs.io/en/latest/installation/. 
4. Open the Suite2p graphical interface following the official GUI instructions: https://suite2p.readthedocs.io/en/latest/gui/. 
5. Load toy_cal_2p.tif and run the Suite2p processing workflow. IMPORTANT: When the Suite2P run pages pops up, navigate to the “registration settings” box on the right and uncheck “use nonrigid registration”. These changes only apply to the toy dataset and are made due to the small pixel size of the toy data.
6. Review and curate the detected ROIs, marking accepted cells and rejected ROIs in Suite2p.
7. Save the Suite2p output. Confirm that the resulting plane directory contains F.npy, Fneu.npy, and iscell.npy.
8. Continue to step 10
9. **If skipping the suite2P step:**  Download the Suite2P output files labelled “suite2P_filecontents.” Confirm that a directory contains F.npy, Fneu.npy, and iscell.npy.
10. In your interface of choice, choose the Suite2P environment and add the following packages to the environment: igraph (v 1.0.0, https://igraph.org/python/tutorial/0.9.9/install.html); leidenalg (v 0.12.0, https://leidenalg.readthedocs.io/en/stable/install.html); umap-learn (v 0.6.0, https://pypi.org/project/umap-learn/); You may additionally need to add matplotlib (v 3.11.2, https://matplotlib.org/stable/install/index.html)
11. Open the notebook in VS Code or JupyterLab and choose the `suite2p` environment as the kernel.
12. In the Config cell near the beginning of the notebook, update suite2p_dir to the local Suite2p plane directory containing F.npy, Fneu.npy, and iscell.npy.
13. Update camera_file and motor_file to the locations of camera_data_v1.csv and motor_data_v1.csv.
14. Set output_dir to the folder where results should be written. If output_dir is an empty string, the notebook uses a motor_results folder inside suite2p_dir.
15. Check camera_time_column and motor_time_column against the actual CSV headers. The current defaults are 'unix_ts' and 'unix_timestamp', respectively.
16.	Run the notebook cells from top to bottom (Run All). If you would like to save figures without displaying them throughout the run, set show_plots = False.
17.	Compare the generated figures with the corresponding files in the Dataverse 'Toy Results' datasets.

## 6. Configuration reference

All settings are fields of the `Config` dataclass near the top of the notebook. The defaults below are the values used for the results.

| Setting | Default | Meaning |
|---|---|---|
| `suite2p_dir` | `/suite2p_output_folder` | folder with the Suite2p output, set this to your own directory (**change this**) |
| `camera_file`, `motor_file` | `camera_data_v1.csv`, `motor_data_v1.csv` | behaviour logs (**change these**; a bare name is looked for in the working folder, then in `suite2p_dir`; or give a full path) |
| `output_dir` | `<suite2p_dir>/motor_results` | where the outputs go |
| `fs` | 15.17 | imaging frame rate in Hz |
| `neuropil_coef` | 0.5 | fraction of the neuropil trace subtracted from each cell |
| `baseline_smooth_frames` | 15 | smoothing used only to estimate the baseline |
| `baseline_percentile` | 20 | the baseline is this percentile in a rolling window |
| `baseline_window_s` | 60 | length of that window (s) |
| `min_f0` | 20 | cells whose median baseline is below this are dropped |
| `dff_smooth_frames` | 5 | light smoothing of dF/F, used by everything downstream (1 = off) |
| `camera_time_column`, `motor_time_column` | `unix_ts`, `unix_timestamp` | timestamp columns of the two logs |
| `camera_rows_to_skip_at_start` / `_at_end` | 1 / 0 | camera rows that have no matching imaging frame |
| `write_dff_sheet` | `True` | also write the merged sheet with a dF/F column per cell (about 95 MB) |
| `add_tif_frame_column` | `True` | add the imaging frame number to that sheet |
| `sheet_decimals` | 5 | decimals for dF/F in that sheet |
| `analyses` | `motor_on: (motor_start, 5, 20)`, `motor_off: (motor_stop, 5, 10)` | name: (event, seconds before, seconds after) |
| `primary_analysis` | `motor_on` | analysis used for heatmaps, reliability, trial stability |
| `phases` | Acceleration 0-4 s, ON 4-10 s, Deceleration 10-14 s, OFF 14-20 s | motor-cycle phases, in seconds from motor start, with plot colours |
| `high_reliability`, `low_reliability` | 0.7, 0.3 | reliability thresholds |
| `trial_response_window_s` | (0.0, 10.0) | window (s from the event) in which a trial's response is measured |
| `response_threshold_sd` | 3.0 | a trial is a response if its peak exceeds this many baseline SDs |
| `trend_alpha` | 0.05 | false-discovery-rate threshold for a significant trend |
| `show_plots` | `True` | `False` = only save figures |
| `n_example_cells`, `n_random_cells` | 3, 10 | cells in the example-trace and random-cell figures |
| `roi_pdf_rows`, `roi_pdf_columns`, `pdf_pages_to_show` | 4, 4, 1 | layout of the per-cell pdfs (16 cells per page); pages displayed in the notebook |
| `trial_heatmap_rois` | `[]` | ROI numbers for which to draw a trial-by-trial heatmap (on demand) |
| `standardize_features` | `False` | z-score timepoints before PCA |
| `n_pcs_to_show`, `n_pcs` | 30, 15 | components in the scree plot; components used |
| `n_neighbors` | 20 | nearest neighbours per cell (clustering and UMAP) |
| `cluster_resolution` | 0.5 | Leiden resolution (higher = more, smaller clusters) |
| `umap_min_dist` | 0.9 | UMAP point spacing (appearance only) |
| `random_seed` | 0 | seed for PCA, Leiden, UMAP and random cell selection |
| `resolution_sweep` | 0.1, 0.2, 0.3, 0.5, 0.75, 1.0 | resolutions for which the number of clusters is printed |

## 7. Code structure for the full pipeline

Every function has a docstring and short comments that explain the purpose of the step in terms of the experiment.

| Step | Function | What it does |
|---|---|---|
| 1 | `load_suite2p` | loads `F.npy`, `Fneu.npy` and the curated labels from `iscell.npy` |
| 2 | `compute_dff` | neuropil correction, baseline, dF/F, quality filter, smoothing; saves `dff_coef0.5.npy` and `dff_cell_idx.npy` if the lines are commented in |
| 3 | `plot_motion_qc` | compares population activity with registration motion |
| 4 | `merge_motor_camera` | puts the motor status on each camera row; pairs camera rows with imaging frames; writes `camera_motor.csv` |
| 5 | `write_dff_sheet` | optional sheet with dF/F columns, with a read-back check |
| 6 | `extract_perievent` | dF/F around each motor start and stop; saves the arrays |
| 7 | `plot_single_cell_qc` | example traces, random cells, per-cell pdfs (and trial heatmaps on demand) |
| 8 | `plot_population_heatmap` | cells sorted by peak time, motor phases marked |
| 9 | `compute_reliability`, `plot_reliability` | odd-even trial reliability |
| 10 | `compute_trial_responses`, `compute_trial_trends`, `plot_trial_stability_population` | stability of responses across trials |
| 11 | `compute_clustering` | PCA, nearest-neighbour graph, Leiden clustering, UMAP, scree and cluster plots |

## 8. Methods

Notation: *F* = raw fluorescence of a cell, *F*<sub>neu</sub> = its neuropil fluorescence, *t* = time or frame.

**dF/F (`compute_dff`)**
- Neuropil correction: *F*<sub>c</sub>(t) = *F*(t) - 0.5 x *F*<sub>neu</sub>(t), for the cells labelled "cell" in `iscell.npy`. The coefficient 0.5 is an assumption.
- Baseline: *F*<sub>c</sub> is smoothed with a 15-frame moving average. *F*<sub>0</sub>(t) is the 20th percentile of the smoothed trace in a window of 60 s (910 frames at 15.17 Hz) centred on t (edge values are repeated at the ends of the recording). Calcium events only add signal, so a low percentile follows the resting level, and the rolling window follows slow drift.
- dF/F(t) = (*F*<sub>c</sub>(t) - *F*<sub>0</sub>(t)) / *F*<sub>0</sub>(t).
- Quality filter: cells whose median *F*<sub>0</sub> is below 20 are dropped, because dividing by a baseline close to zero gives unstable values.
- dF/F is then smoothed with a 5-frame moving average; all later steps use this trace.

**Behaviour merge (`merge_motor_camera`)**
- The motor log records only status changes, and its timestamps never coincide exactly with camera timestamps. Each camera row therefore takes the trial number and event of the latest motor event with a timestamp at or before the frame's timestamp, so an event first appears on the first camera frame at or after it (at most about one frame later). Rows before the first event stay blank.
- Camera rows are paired with imaging frames by position: camera row k+1 with imaging frame k (row 0 is skipped). The notebook stops with an error if the counts do not match after skipping.

**Motor-aligned arrays (`extract_perievent`)**
- Time 0 is the imaging frame on which an event first appears. For `motor_on` the window is 76 frames before to 303 frames after (-5 to +20 s); for `motor_off` 76 before to 152 after (-5 to +10 s). Events whose window leaves the recording are dropped.
- Array shape: cells x timepoints x events. Trial averages and SEM (standard deviation with n-1, divided by the square root of the number of events) are computed over events.

**Reliability (`compute_reliability`)**: Pearson correlation between the trial-average of odd-numbered trials (1, 3, 5, ...) and of even-numbered trials (2, 4, 6, ...), across all timepoints of `motor_on` window. Cells with r >= 0.7 are called reliable.

**Trial-to-trial stability (`compute_trial_responses`, `compute_trial_trends`)**
- Response probability on a trial = fraction of cells that responded on it. Trends over trials use the Spearman rank correlation between response size and trial number for each cell, with Benjamini-Hochberg false-discovery-rate correction across cells (q < 0.05).

**Clustering (`compute_clustering`)**
- Each cell's feature vector is its trial-averaged dF/F in the `motor_on` window followed by that in the `motor_off` window.
- PCA (15 components, centred) -> nearest-neighbour graph (20 neighbours, made symmetric) -> Leiden clustering (`RBConfigurationVertexPartition`, resolution 0.5, seed 0). Clusters are numbered from largest to smallest.
- UMAP (20 neighbours, minimum distance 0.9, seed 0) is computed from the same components and is only used to draw the cells; the clusters are not derived from it.

## 9. Outputs

All files are written to `<suite2p_dir>/motor_results/` unless stated. `<analysis>` is `motor_on` or `motor_off`.

| File | Content |
|---|---|
| `<suite2p_dir>/dff_coef0.5.npy`, `<suite2p_dir>/dff_cell_idx.npy` | dF/F (cells x frames) and the Suite2p ROI number of each row. only produced if the code is switched from being commented out. |
| `camera_motor.csv` | camera log with the motor event and trial number on every row |
| `camera_motor_dff.csv` | the same plus the imaging frame number and one dF/F column per cell (optional) |
| `cluster_labels.csv` | ROI number, cluster, UMAP coordinates |
| `config_used.json` | every setting of the run |
| `peri_event_motor_on.pdf` | mean dF/F +/- SEM of every cell around the event |
| `dff_example_cells.png`, `dff_random_cells.png`, `motion_qc.png` | quality-control figures |
| `population_heatmap.png` | population summaries |
| `trial_stability_population.png` | stability across trials |
| `pca_scree.png`, `umap_clusters.png`, `cluster_mean_responses_peri_event.png` | clustering |

## 10. Known outputs for checking analysis replication

Using the toy data to run the analyses should produce the following values. The result figures can be found on the Dataverse. Note that these results are different from those produced using the original data used to develop the pipeline.

- 93 curated cells; 92 kept after the baseline filter.
- 12 usable events in each analysis.
- Reliability: mean 0.854, median 0.934.
- 4 of 92 cells with a significant trend of response size over trials (q < 0.05).
- Clustering: 3 clusters with the following sizes: 35, 30, 27.

`camera_motor.csv` is produced by plain text processing and should be byte-identical to the deposited file. Other arrays and tables should match to numerical precision. Reproducibility notes:
- All random steps use `random_seed = 0`, but UMAP and Leiden results can differ with other package versions or processors, so exact cluster numbers are only expected with the versions in section 4.

## 11. Citation

This code and these data were created with the hopes that they can be widely used. Per the CC0 license, permission is not needed to use the contents provided in this Github.


## 12. References

Software and methods used:

- Benjamini Y, Hochberg Y. Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society B* 57, 289-300 (1995).
- Chen T-W, et al. Ultrasensitive fluorescent proteins for imaging neuronal activity. *Nature* 499, 295-300 (2013). https://doi.org/10.1038/nature12354
- Harris CR, et al. Array programming with NumPy. *Nature* 585, 357-362 (2020).
- Hunter JD. Matplotlib: a 2D graphics environment. *Computing in Science & Engineering* 9, 90-95 (2007).
- McInnes L, Healy J, Melville J. UMAP: uniform manifold approximation and projection for dimension reduction. arXiv:1802.03426 (2018).
- Pachitariu M, Stringer C, et al. Suite2p: beyond 10,000 neurons with standard two-photon microscopy. bioRxiv (2017). https://doi.org/10.1101/061507
- Pedregosa F, et al. Scikit-learn: machine learning in Python. *Journal of Machine Learning Research* 12, 2825-2830 (2011).
- Stringer C, Wang T, Michaelos M, Pachitariu M. Cellpose: a generalist algorithm for cellular segmentation. *Nature Methods* 18, 100-106 (2021). https://doi.org/10.1038/s41592-020-01018-x
- Traag VA, Waltman L, van Eck NJ. From Louvain to Leiden: guaranteeing well-connected communities. *Scientific Reports* 9, 5233 (2019). https://doi.org/10.1038/s41598-019-41695-z
- Virtanen P, et al. SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* 17, 261-272 (2020).
- Yu, CH., Stirman, J.N., Yu, Y. et al. Diesel2p mesoscope with dual independent scan engines for flexible capture of dynamics in distributed neural circuitry. Nat Commun 12, 6639 (2021). https://doi.org/10.1038/s41467-021-26736-4
