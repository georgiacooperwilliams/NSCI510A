"""
ΔF/F Analysis for 2-Photon Calcium Imaging Data
=================================================

This script walks through a basic pipeline for extracting ΔF/F traces
from a single-session 2-photon TIFF file, for a set of regions of
interest (ROIs) that you define.

WHAT YOU NEED INSTALLED (run this once in a terminal):
    pip install tifffile numpy matplotlib

HOW TO USE THIS SCRIPT (as a beginner):
    1. Change TIFF_PATH below to point to your actual file.
    2. Run the script once with only steps 1-2 active (see bottom of file)
       to look at the mean projection image and figure out pixel
       coordinates for your ROIs.
    3. Fill in your ROI coordinates in the ROIS dictionary.
    4. Run the whole script to get ΔF/F traces and a plot.

This uses simple RECTANGULAR ROIs (defined by pixel coordinates) to
keep things beginner-friendly. Once you're comfortable, you can:
    - Define circular/polygon ROIs (via masks)
    - Import ROIs drawn in ImageJ/Fiji (via the `roifile` package)
    - Move to automated cell segmentation (e.g., Suite2p, CaImAn)
"""

import numpy as np
import tifffile
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------
# STEP 1: Load the TIFF stack
# ---------------------------------------------------------------------

def load_tiff_stack(filepath):
    """
    Load a multi-frame TIFF file into a numpy array.

    Returns
    -------
    stack : np.ndarray
        Shape is typically (n_frames, height, width) for a single-channel,
        single-plane 2P recording. If your file has multiple channels or
        planes, the shape may differ (e.g., n_frames, n_channels, h, w) —
        check the printed shape and let me know if it looks unexpected.
    """
    stack = tifffile.imread(filepath)
    print(f"Loaded stack with shape: {stack.shape}")
    print(f"Data type: {stack.dtype}")
    return stack


# ---------------------------------------------------------------------
# STEP 2: Look at the data to choose ROI coordinates
# ---------------------------------------------------------------------

def show_mean_projection(stack):
    """
    Display the average image across all frames. This is the standard
    way to visually locate your cells/structures before drawing ROIs,
    since a single frame is usually too noisy to see much.

    After this pops up, hover your mouse over the image in the
    matplotlib window — it will show you (x, y) pixel coordinates in
    the toolbar, which you can use to define ROI boxes below.
    """
    mean_img = stack.mean(axis=0)
    plt.figure(figsize=(6, 6))
    plt.imshow(mean_img, cmap="gray")
    plt.title("Mean projection (hover to read pixel coordinates)")
    plt.colorbar(label="Mean intensity")
    plt.show()
    return mean_img


# ---------------------------------------------------------------------
# STEP 3: Define ROIs and extract raw fluorescence traces
# ---------------------------------------------------------------------

# def define_roi_rectangle(x_start, x_end, y_start, y_end):
#     """
#     Package up rectangular ROI coordinates into a simple dict.
#     Coordinates are in pixels: x = columns, y = rows.
#     """
#     return {"x_start": x_start, "x_end": x_end, "y_start": y_start, "y_end": y_end}


# def extract_roi_trace(stack, roi):
#     """
#     Extract the raw fluorescence trace for one ROI: the mean pixel
#     intensity within the ROI, computed separately for every frame.

#     Returns
#     -------
#     trace : np.ndarray, shape (n_frames,)
#     """
#     x0, x1 = roi["x_start"], roi["x_end"]
#     y0, y1 = roi["y_start"], roi["y_end"]
#     roi_pixels = stack[:, y0:y1, x0:x1]   # (frames, roi_height, roi_width)
#     trace = roi_pixels.mean(axis=(1, 2))  # average over the ROI, per frame
#     return trace


# ---------------------------------------------------------------------
# STEP 4: Compute ΔF/F
# ---------------------------------------------------------------------

# def compute_f0_percentile(trace, percentile=8):
#     """
#     Estimate baseline fluorescence (F0) as a low percentile of the
#     whole trace. This is a common, robust choice for calcium imaging:
#     true signal is transient increases above baseline, so the lower
#     tail of the distribution approximates "resting" fluorescence.

#     Alternative approaches (swap in as needed):
#         - Mean of the first N frames (only good if session starts
#           "quiet", with no evoked activity)
#         - A sliding-window percentile, to allow F0 to drift slowly
#           over a long session (useful if you see photobleaching)
#     """
#     return np.percentile(trace, percentile)


# def compute_dff(trace, percentile=8):
#     """
#     Compute ΔF/F = (F - F0) / F0 for a single trace.

#     Returns
#     -------
#     dff : np.ndarray, shape (n_frames,)
#     f0  : float, the baseline value used
#     """
#     f0 = compute_f0_percentile(trace, percentile)
#     dff = (trace - f0) / f0
#     return dff, f0


# # ---------------------------------------------------------------------
# # STEP 5: Plot
# # ---------------------------------------------------------------------

# def plot_dff_traces(dff_dict, frame_rate=None):
#     """
#     Plot ΔF/F traces for multiple ROIs, stacked vertically.

#     Parameters
#     ----------
#     dff_dict : dict of {roi_name: dff_array}
#     frame_rate : float, optional
#         Frames per second. If given, x-axis is in seconds; otherwise
#         it's in frame number.
#     """
#     n_rois = len(dff_dict)
#     fig, axes = plt.subplots(n_rois, 1, figsize=(10, 2.5 * n_rois), sharex=True)
#     if n_rois == 1:
#         axes = [axes]

#     for ax, (name, dff) in zip(axes, dff_dict.items()):
#         n_frames = len(dff)
#         if frame_rate:
#             x = np.arange(n_frames) / frame_rate
#             xlabel = "Time (s)"
#         else:
#             x = np.arange(n_frames)
#             xlabel = "Frame"
#         ax.plot(x, dff, linewidth=0.8)
#         ax.set_ylabel("ΔF/F")
#         ax.set_title(name)

#     axes[-1].set_xlabel(xlabel)
#     plt.tight_layout()
#     plt.show()


# ---------------------------------------------------------------------
# MAIN — edit this section for your data
# ---------------------------------------------------------------------

if __name__ == "__main__":

    # --- Path to your TIFF file ---
    TIFF_PATH = "/Users/georgia/Library/CloudStorage/OneDrive-UBC/ubc/2p imaging/2P Imaging/M250923_1274620_day1_00001.tif"  # <-- CHANGE THIS

    # --- Load ---
    stack = load_tiff_stack(TIFF_PATH)

    # --- Look at the data first (comment this out once you have ROI coords) ---
    show_mean_projection(stack)

    # # --- Define your ROIs here, using coordinates from the mean projection ---
    # # Add as many as you need. Format: (x_start, x_end, y_start, y_end)
    # ROIS = {
    #     "ROI_1": define_roi_rectangle(x_start=50, x_end=70, y_start=100, y_end=120),
    #     "ROI_2": define_roi_rectangle(x_start=150, x_end=170, y_start=80, y_end=100),
    # }

    # # --- Extract raw traces and compute ΔF/F for each ROI ---
    # dff_traces = {}
    # for name, roi in ROIS.items():
    #     raw_trace = extract_roi_trace(stack, roi)
    #     dff, f0 = compute_dff(raw_trace, percentile=8)
    #     dff_traces[name] = dff
    #     print(f"{name}: F0 = {f0:.2f}, mean ΔF/F = {dff.mean():.3f}")

    # # --- Plot ---
    # # Set frame_rate if you know your acquisition rate (frames per second)
    # plot_dff_traces(dff_traces, frame_rate=None)