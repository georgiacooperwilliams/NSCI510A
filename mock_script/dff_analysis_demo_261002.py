import numpy as np
import tifffile
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------
# STEP 1: Load the TIFF stack
# ---------------------------------------------------------------------

def load_tiff_stack(filepath):
    stack = tifffile.imread(filepath)
    print(f"Loaded stack with shape: {stack.shape}")
    return stack


# ---------------------------------------------------------------------
# STEP 2: Plot the mean projection of the stack
# ---------------------------------------------------------------------

def show_mean_projection(stack):
    mean_img = stack.mean(axis=0)
    plt.figure(figsize=(6, 6))
    plt.imshow(mean_img, cmap="gray")
    plt.title("Mean projection")
    plt.colorbar(label="Mean intensity")
    plt.show()
    return mean_img

# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

# --- Path to the mock TIFF file (put it next to this script, or edit this) ---
MOCK_TIFF_PATH = "/Users/georgia/Library/CloudStorage/OneDrive-UBC/ubc/2026-2027/NSCI510A/NSCI510A-1/mock_2p_data.tif"

# --- Load ---
tiff_array = load_tiff_stack(MOCK_TIFF_PATH)

# --- Look at the data ---
show_mean_projection(tiff_array)