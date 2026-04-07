"""
File: utils_compare_output.py
Description: Helper functions for CompareResults class
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""
import numpy as np
import re

# function to define key for the sorted function
def num_tags(file_name):
    """Extract numerical tag present at the very end of file_name.
    Ruturn int type to sort the dataset accordingly."""
    try:
        f_tag = int(file_name.split("_")[-1].split(".")[0])

    except (IndexError, ValueError):
        print(
            "Append Numerical tags at the end of file name to define "
            "file ordering for video processing."
        )

        exit()

    return f_tag


def remove_arr_border(arr, lst):
    """This function removes border from the given ARR.
    If ARR is 3 channel, the shape is assumed to be: (ch, h, w)."""

    # add axis
    if len(arr.shape) == 2:
        arr = arr.reshape((1, arr.shape[0], arr.shape[1]))

    # if lst has only one integer, equal amount of
    # rows/columns are removed from all sides
    if len(lst) == 1:
        if lst[0] != 0:
            return  arr[:, lst[0] : -lst[0], lst[0] : -lst[0]]

    elif len(lst) == 4:
        top, bottom = lst[0], lst[1]
        left, right = lst[2], lst[3]

        # remove rows from top only
        if top:
            arr = arr[:, top:, :]

        # remove rows from bottom only
        if bottom:
            arr = arr[:, 0:-bottom, :]

        # remove cols from left only
        if left:
            arr = arr[:, :, left:]

        # remove cols from right only
        if right:
            arr = arr[:, :, 0:-right]
    else:
        print("No border removed. Length of input list should be 1 or 4.")
        arr = arr.copy()

    return arr[0, :, :] if arr.shape[0] == 1 else arr


def remove_rows_for_comparison(rm_array, rtl_array, num):
    """This function  removes N rows from top of the RTL _ARR and
    NUM rows from the bottom of GM_ARR for comparison purposes.
    If ARR is 3 channel, the shape is assumed to be: (ch, h, w)"""

    # add axis
    if len(rm_array.shape) == 2:
        rm_array = rm_array[0:-num, :]
        rtl_array = rtl_array[0:-num, :]
    else:
        rm_array = rm_array[:, 0:-num, :]
        rtl_array = rtl_array[:, num:, :]

    return rm_array, rtl_array


def reconstruct_yuv_from_444_custom(yuv_444_custom, width, height):
    """
    Reconstruct a YUV from YUV 444 format
    """
    # Create an empty 3D YUV image (height, width, channels)
    yuv_img = np.zeros((height, width, 3), dtype=np.uint8)

    # Rearrange the flattened 4:2:2 YUV data back to 3D YUV format
    yuv_img[:, 0::1, 0] = yuv_444_custom[0::3].reshape(height, -1)
    yuv_img[:, 0::1, 1] = yuv_444_custom[1::3].reshape(height, -1)
    yuv_img[:, 0::1, 2] = yuv_444_custom[2::3].reshape(height, -1)

    return yuv_img


def reconstrct_yuv422_for_rtl(arr, height, width):
    """Reconstruct a YUV from YUV 422 format."""

    # Create an empty 3D YUV image (height, width, channels)
    rtl_img = np.zeros((height * width * 2,), dtype=np.uint16)

    # select y, u and v channels from the binary input array
    arr_y = arr[0::3]
    arr_c = arr[1::3]

    # Rearrange the channels to construct 3D YUV image
    rtl_img[0::2] = arr_y
    rtl_img[1::2] = arr_c

    return rtl_img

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
