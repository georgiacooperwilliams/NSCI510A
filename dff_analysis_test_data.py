"""
ΔF/F Analysis for 2-Photon Calcium Imaging Data
=================================================

This script walks through a basic pipeline for extracting ΔF/F traces
from a single-session 2-photon TIFF file, for a set of regions of
interest (ROIs) that you define.

This version is pre-filled to run on a small MOCK dataset
(mock_2p_data.tif, 600 frames, 128x128 pixels, ~3 synthetic "cells"
with simulated calcium transients) so you can verify the pipeline
works correctly before pointing it at your real, much larger, data.

WHAT YOU NEED INSTALLED (run this once in a terminal):
    pip install tifffile numpy matplotlib

HOW TO USE THIS SCRIPT:
    1. Put mock_2p_data.tif in the same folder as this script
       (or update MOCK_TIFF_PATH below to point to wherever you saved it).
    2. Run the whole script. The ROIs below are already set to match
       the 3 synthetic cells, so you should see 3 ΔF/F traces with
       visible transient "events" in the plot.
    3. Once you've confirmed this works, swap in your real TIFF path
       and real ROI coordinates -- but for a ~23 GB file, come back to
       me first, since the approach needs to change to avoid loading
       everything into memory at once.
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
        single-plane 2P recording.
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
    Display the average image across all frames -- the standard way to
    visually locate cells/structures before drawing ROIs.
    Hover your mouse over the image in the matplotlib window to read
    off (x, y) pixel coordinates.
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

def define_roi_rectangle(x_start, x_end, y_start, y_end):
    """Package rectangular ROI coordinates into a dict. Units: pixels."""
    return {"x_start": x_start, "x_end": x_end, "y_start": y_start, "y_end": y_end}


def extract_roi_trace(stack, roi):
    """
    Extract the raw fluorescence trace for one ROI: the mean pixel
    intensity within the ROI, computed separately for every frame.
    """
    x0, x1 = roi["x_start"], roi["x_end"]
    y0, y1 = roi["y_start"], roi["y_end"]
    roi_pixels = stack[:, y0:y1, x0:x1]
    trace = roi_pixels.mean(axis=(1, 2))
    return trace


# ---------------------------------------------------------------------
# STEP 4: Compute ΔF/F
# ---------------------------------------------------------------------

def compute_f0_percentile(trace, percentile=8):
    """
    Estimate baseline (F0) as a low percentile of the trace -- a robust
    choice for calcium imaging, since real signal is transient increases
    above baseline.
    """
    return np.percentile(trace, percentile)


def compute_dff(trace, percentile=8):
    """Compute ΔF/F = (F - F0) / F0 for a single trace."""
    f0 = compute_f0_percentile(trace, percentile)
    dff = (trace - f0) / f0
    return dff, f0


# ---------------------------------------------------------------------
# STEP 5: Plot
# ---------------------------------------------------------------------

def plot_dff_traces(dff_dict, frame_rate=None):
    """Plot ΔF/F traces for multiple ROIs, stacked vertically."""
    n_rois = len(dff_dict)
    fig, axes = plt.subplots(n_rois, 1, figsize=(10, 2.5 * n_rois), sharex=True)
    if n_rois == 1:
        axes = [axes]

    for ax, (name, dff) in zip(axes, dff_dict.items()):
        n_frames = len(dff)
        if frame_rate:
            x = np.arange(n_frames) / frame_rate
            xlabel = "Time (s)"
        else:
            x = np.arange(n_frames)
            xlabel = "Frame"
        ax.plot(x, dff, linewidth=0.8)
        ax.set_ylabel("ΔF/F")
        ax.set_title(name)

    axes[-1].set_xlabel(xlabel)
    plt.tight_layout()
    plt.show()


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

if __name__ == "__main__":

    # --- Path to the mock TIFF file (put it next to this script, or edit this) ---
    MOCK_TIFF_PATH = "/Users/georgia/Library/CloudStorage/OneDrive-UBC/ubc/2026-2027/NSCI510A/NSCI510A-1/mock_2p_data.tif"

    # --- Load ---
    stack = load_tiff_stack(MOCK_TIFF_PATH)

    # --- Look at the data ---
    show_mean_projection(stack)

    # --- ROIs pre-filled to match the 3 synthetic cells in the mock data ---
    ROIS = {
        "cell_1": define_roi_rectangle(x_start=30, x_end=50, y_start=30, y_end=50),
        "cell_2": define_roi_rectangle(x_start=80, x_end=100, y_start=30, y_end=50),
        "cell_3": define_roi_rectangle(x_start=50, x_end=80, y_start=75, y_end=105),
    }

    # --- Extract raw traces and compute ΔF/F for each ROI ---
    dff_traces = {}
    for name, roi in ROIS.items():
        raw_trace = extract_roi_trace(stack, roi)
        dff, f0 = compute_dff(raw_trace, percentile=8)
        dff_traces[name] = dff
        print(f"{name}: F0 = {f0:.2f}, mean dF/F = {dff.mean():.3f}")

    # --- Plot ---
    plot_dff_traces(dff_traces, frame_rate=None)
