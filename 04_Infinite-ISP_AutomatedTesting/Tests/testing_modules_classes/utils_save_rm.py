"""
File: utils_save_rm.py
Description: Helper functions for SAVE_RM_RESULTS class
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""
import os
from pathlib import Path
from shutil import move
import numpy as np

# function to define key for the sorted function
def num_tags(file_name):
    """Extract numerical tag present at the very end of file_name."""
    try:
        f_tag = int(file_name.split("_")[-1].split(".")[0])

    except (IndexError, ValueError):
        print(
            "Append Numerical tags at the end of file name to define "
            "file ordering for video processing."
        )

        exit()

    return f_tag


def find_files(filename, search_path):
    """
    This function is used to find the files in the search_path
    """
    for _, _, files in os.walk(search_path):
        if filename in files:
            return True
    return False


def rename_files(path, sub_str):
    """This function appends In_ substring to files which are input to the DUT.
    These files are identified by SUB_STR."""

    files = [f_name for f_name in os.listdir(path) if sub_str in f_name]
    for file in files:
        new_name = "In_" + "_".join(file.split("_")[1:])
        os.rename(path / file, path / new_name)


def restructure_dir(path, out_module_name):
    """
    This function restuctures the given folder as follows:
    Folder (specified by path)
    ├── out_frames
    ├── RM_out
    ├── input (input files to run RTL simulation)
    ├── config
    ├── isp_pipeline_log.txt
    ├── tv_config.yml
    └── outputs of modules in DUT (is save_all_dut_out flag is enabled)
    """
    files = [
        f_name.name
        for f_name in path.iterdir()
        if f_name.suffix in [".npy", ".png", ".txt"]
    ]

    in_dir = Path(path).joinpath("input")
    out_dir = Path(path).joinpath("RM_out")

    in_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    for file in files:
        if file[0:3] == "In_":
            move(path / file, in_dir / file)

        if "Out_" + out_module_name + "_" in file:
            move(path / file, out_dir / file)


def convert_npytobin(path, nametag, raw_ext=".bin"):
    """This function takes a numpy array and saves each channel of the single
    file (.npy) as a binary file (.bin) in the given directory."""

    dir_path = "./" + str(Path(path).parent) + "/"
    in_filename = str(Path(path).stem)

    try:
        np_arr = np.load(path)
    except ValueError:
        np_arr = np.load(path, allow_pickle=False)
        print("ValueError in", in_filename)
    if len(np_arr.shape) == 3:
        for idx, channel in enumerate(nametag):
            filename = channel + "_" + in_filename + raw_ext
            with open(dir_path + filename, "wb") as raw_file:
                np_arr[:, :, idx].tofile(raw_file)
    else:
        if len(np_arr.shape) != 2:
            print("Input array must be a 2D array. Input array not saved.")
            return
        with open(dir_path + in_filename + raw_ext, "wb") as raw_file:
            np_arr.tofile(raw_file)
        return np_arr


def get_input_tv(path):
    """This function converts the NumPy arrays to binary files in input folder,
    and reorders the output files to ensure accurate comparison."""

    # for Input files convert npy to raw
    filelist = [file.name for file in (path / "input").iterdir() if file.suffix == ".npy"]
    if not filelist:
        print("No files found with extension .npy in input directory!")
        exit()
    
    # check if module output is 3 channel
    rgb_or_yuv_out = [
        "demosaic",
        "color_correction_matrix",
        "gamma_correction",
        "color_space_conversion",
        "sharpen",
        "2d_noise_reduction",
        "rgb_conversion",
        "invalid_region_crop",
        "on_screen_display",
        "scale",
        "yuv_conversion_format",
    ]
    any_file_name = filelist[0]

    if any([m_name in any_file_name for m_name in rgb_or_yuv_out]):
        f_nametag = "RGB"
    else:
        f_nametag = ""

    for file in filelist:
        f_path = path / "input" / file
        convert_npytobin(f_path, f_nametag)

    # for output files change sequence of channels (h,w,ch)-->(ch,h,w)
    files = [file.name for file in (path / "RM_out").iterdir() if file.suffix == ".npy"]
    
    for file in files:
        f_path = path / "RM_out" / file
        np_arr = np.load(f_path)
        if len(np_arr.shape) == 3:
            out_arr = arrange_channels(np_arr)
            np.save(path / "RM_out" / file, out_arr)


def arrange_channels(arr):
    """This function changes the shape of the NumPy array
    ARR from (height,width,channel) to (channel, height, width)"""
    if len(arr.shape) != 3:
        print("Input array must be 3D. Input array not modified.")
        return
    height, width, channel = arr.shape
    out_arr = np.zeros((channel, height, width), arr.dtype)
    out_arr[0, :, :] = arr[:, :, 0]
    out_arr[1, :, :] = arr[:, :, 1]
    out_arr[2, :, :] = arr[:, :, 2]

    return out_arr
