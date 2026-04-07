"""
File: compare_output.py
Description: This file can be used to compare FPGA/RTL results and 3A stats
with results generated using the Reference model.
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""

import re
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from testing_modules_classes import utils_compare_output as utils


class CompareResults:

    """Comapre FPGA/RTL results with Reference model results."""

    def __init__(
        self,
        path_to_rtl_or_fpga_results,
        path_to_rm_results,
        remove_rows,
        remove_border,
    ):
        self.path_to_rm_results = Path(path_to_rm_results)
        self.path_to_rtl_or_fpga_results = Path(path_to_rtl_or_fpga_results)
        self.remove_rows = remove_rows
        self.remove_border = remove_border

    def compare_arrays(self, save_path):
        """Compare FPGA/RTL and RM output arrays."""

        try:
            not_equal_elements = np.not_equal(self.rm_arr, self.fpga_or_rtl_arr)
        except ValueError:
            print("Arrays cannot be compared. Check parameter configuration.")
            exit()

        count = np.count_nonzero(not_equal_elements)
        perc_count = np.round(count / self.rm_arr.size * 100, 2)

        name_tag, frame_tag = self.get_nametag_and_frametag(self.rm_outpath.name)
        
        if "_" not in frame_tag:
            frame_tag = "_" + frame_tag
        
        with open(save_path, "a") as file:
            print("=" * 50, file=file)
            print("Filename: ", name_tag + str(frame_tag), file=file)
            print("Remove rows = ", self.remove_rows, file=file)
            print("Remove border = ", self.remove_border, file=file)
            print(
                "Array match = ",
                np.array_equal(self.fpga_or_rtl_arr, self.rm_arr),
                file=file,
            )  # Returns true or False
            print(
                f"Mismatch Pixels = {perc_count}%", file=file
            )  # Returns number of pixels not matching

            diff = self.fpga_or_rtl_arr - self.rm_arr
            rmse = np.round(np.sqrt(np.mean(diff**2)), 2)
            print("Root MSE: ", rmse, file=file)
            print("Maximum difference: ", np.max(np.abs(diff)), file=file)
            print("Minimum difference: ", np.min(np.abs(diff)), file=file)

    def get_nametag_and_frametag(self, filename):
        """Extract nametag from filename. The nametag is defined to be the first
        substring when the filename is splitted with underscore."""

        pattern = re.match(
            r"(.+)_(\d+)x(\d+)_(\d+)(?:bit|bits)_(RGGB|GRBG|GBRG|BGGR)(_\d+|)",
            filename,
        )
        try:
            name_tag = pattern.group(1).split("_")[-1]
            frame_tag = list(pattern.groups())[-1] 

        except AttributeError:
            print("Invalid filename format.")
            print(
                "The correct format is <imgname>_<imgwidth>x<imgheight>_<xbits>_<bayerpattern>.raw."
            )
            exit()
        return name_tag, frame_tag

    def get_filepaths(self):

        """Get lists with respective filepaths to be compared."""

        self.rm_filepaths = []
        self.fpga_or_rtl_filepaths = []

        # get the filepaths to fpga/rtl binary files
        rm_files = [
            filepath.name
            for filepath in self.path_to_rm_results.iterdir()
            if filepath.suffix == ".npy"
        ]

        # sort these files
        rm_files = sorted(rm_files)

        # Extract the corresponding output file from RM results
        for rm_file in rm_files:

            name_tag, frame_tag = self.get_nametag_and_frametag(rm_file)

            # Use name_tag and frame_tag to look for respective RM output
            fpga_or_rtl_file = [
                file.name
                for file in self.path_to_rtl_or_fpga_results.iterdir()
                if re.fullmatch(rf"(.+)_{name_tag}_(.+)({frame_tag}\.bin)", file.name)
            ]

            if len(fpga_or_rtl_file) == 1:
                self.rm_filepaths.append(self.path_to_rm_results / rm_file)
                self.fpga_or_rtl_filepaths.append(
                    self.path_to_rtl_or_fpga_results / fpga_or_rtl_file[0]
                )
            else:
                # Add None if file not found
                self.rm_filepaths.append(None)
                self.fpga_or_rtl_filepaths.append(None)

        return self.rm_filepaths, self.fpga_or_rtl_filepaths

    def comaprison_is_valid(self):
        """Check if results for FPGA/RTL and RM are found at the datapaths
        using filepaths lists."""

        if None in self.rm_filepaths + self.fpga_or_rtl_filepaths:
            print("Found empty directory. Make sure that filenames are consistent.")
            exit()
        return True

    def get_img_size(self):

        """Get output image size using RM output filename or RM output array."""

        # for 1 channel image
        if len(self.rm_arr.shape) == 2:
            height, width = self.rm_arr.shape
        # For YUV image
        elif "yuv_conversion_format" in self.rm_outpath.name:
            size = re.search(r"\d+x\d+", self.rm_outpath.name)
            width, height = map(int, size.group().split("x"))
        # for 3 channel image
        else:
            height, width = self.rm_arr.shape[1], self.rm_arr.shape[2]

        return height, width

    def load_rm_arr(self):
        """Load RM array"""
        rm_arr = np.load(self.rm_outpath)

        if "yuv_conversion_format_444" in self.rm_outpath.name:
            # get size of the array from filename 
            filename = self.rm_outpath.name
            width, height = re.findall(r'(\d+)x(\d+)', filename)[0]
        
            rm_arr = utils.reconstruct_yuv_from_444_custom(
                rm_arr, int(width), int(height)
            )
            rm_arr = utils.arrange_channels(rm_arr).astype("uint16")

        return rm_arr

    def load_fpga_or_rtl_arr(self, height, width):
        """Load the FPGA/RTL array as uint16 and reshape to
        match the shape of RM array."""

        # load FPGA/RTL output
        with open(self.fpga_or_rtl_outpath, "rb") as file:
            arr = np.fromfile(file, dtype=np.uint16)

        try:
            # For YUV module, flatten array is compared
            if "yuv_conversion_format_422" in self.rm_outpath.name:
                rtl_arr = utils.reconstrct_yuv422_for_rtl(arr, height, width)

            # for 1 channel output
            elif len(self.rm_arr.shape) == 2:
                rtl_arr = arr[::3].reshape((height, width))

            # for 3 channel output
            else:
                arr_y = arr[::3].reshape((height, width))
                arr_u = arr[1::3].reshape((height, width))
                arr_v = arr[2::3].reshape((height, width))

                # concatenate the arrays along the new axis
                rtl_arr = np.stack([arr_y, arr_u, arr_v], axis=0)

        except ValueError:
            print(
                f"{self.fpga_or_rtl_outpath.name} array cannot be "
                f"reshaped to a size {width}x{height}"
            )
            exit()
        return rtl_arr

    def create_df_from_isp_logs(self, txt_path):
        """This function extracts the 3A stats printed in the ISP pipleine
        logs and returns a pandas data frame to facilitate stats comparison."""

        # read txt file
        with open(txt_path) as file:
            text = file.read()

        # create an empty dataframe
        dataframe = pd.DataFrame(
            columns=[
                "Frame",
                "WB_RGain",
                "WB_BGain",
                "DG_Gain",
                "AWB_RGain",
                "AWB_BGain",
                "AE_Skewness",
                "Target_Skewness",
                "AE_Response",
            ]
        )

        # Extract filenames
        pattern = r"Filename:\s+(.*)\n"
        filenames = re.findall(pattern, text)
        frame_num = [int(f_name.split("_")[-1].split(".")[0]) for f_name in filenames]
        dataframe["Frame"] = frame_num

        # Extract AWB R and B gain and save the hex values as strings in the dataframe
        r_awb_pattern = r"(?i)-\s+AWB\s+-\s+RGain\s+=\s+([01]{16})"
        r_awb_gains = re.findall(r_awb_pattern, text)
        awb_rgain = list(map(hex, [int(binary_val, 2) for binary_val in r_awb_gains]))
        dataframe["AWB_RGain"] = awb_rgain

        b_awb_pattern = r"(?i)-\s+AWB\s+-\s+BGain\s+=\s+([01]{16})"
        b_awb_gains = re.findall(b_awb_pattern, text)
        awb_bgain = list(map(hex, [int(binary_val, 2) for binary_val in b_awb_gains]))
        dataframe["AWB_BGain"] = awb_bgain

        # Extract WB R and B gain and save the hex values as strings in the dataframe
        r_wb_pattern = r"-\s+WB\s+-\s+red gain \(U16\.8\):.*([01]{16})"
        r_wb_gains = re.findall(r_wb_pattern, text)
        wb_rgain = list(map(hex, [int(binary_val, 2) for binary_val in r_wb_gains]))
        dataframe["WB_RGain"] = wb_rgain

        b_wb_pattern = r"-\s+WB\s+-\s+blue gain \(U16\.8\):.*([01]{16})"
        b_wb_gains = re.findall(b_wb_pattern, text)
        wb_bgain = list(map(hex, [int(binary_val, 2) for binary_val in b_wb_gains]))
        dataframe["WB_BGain"] = wb_bgain

        # Extract Digital gain for current frame and save the integer values in dataframe
        dg_pattern = r"-\s+DG\s+-\s+Applied Gain\s+=\s+(\d+)"
        dg_idx = re.findall(dg_pattern, text)
        dg_idx = [int(val) for val in dg_idx]
        dataframe["DG_Gain"] = dg_idx

        # Extract AE response and save as integer values in dataframe
        ae_res_pattern = r"(?i)-\s+3A\s+Stats\s+-\s+AE Feedback\s+=\s+(\w+\s?\w+)"
        ae_res = re.findall(ae_res_pattern, text)

        for idx, response in enumerate(ae_res):
            if response == "Underexposed":
                ae_res[idx] = -1
            elif response == "Overexposed":
                ae_res[idx] = 1
            elif response == "Correct Exposure":
                ae_res[idx] = 0

        dataframe["AE_Response"] = ae_res

        # Extract AE target skeness and save the hex values as strings in dataframe
        target_skewness_pattern = (
            r"-\s+AE\s+-\s+Histogram Skewness Range\s+=\s+(\d+\.\d+)"
        )
        ae_tar_skewness = re.findall(target_skewness_pattern, text)
        ae_tar_skewness = [hex(int(float(val) * 256)) for val in ae_tar_skewness]
        dataframe["Target_Skewness"] = ae_tar_skewness

        # Extract AE approx skeness and save the hex values as strings in dataframe
        skewness_pattern = r"-\s+AE\s+-\s+Approx_Skewness Int\s+=\s+-?(\d+\.\d+)"
        ae_skewness = re.findall(skewness_pattern, text)
        ae_skewness = [hex(int(float(val) * 256)) for val in ae_skewness]
        dataframe["AE_Skewness"] = ae_skewness

        dataframe.to_csv(f"{txt_path.parent}/RM_Stats_Debug.xlsx", index=False)

        return dataframe

    def create_df_for_rtl_stats(self, path_to_stats_dir):
        """The function creates a pandas dataframe to compile the
        rtl stats from the binary files present in the input directory."""

        update_frames = True
        
        # get DG gain array from the config file
        config_path = list(path_to_stats_dir.parent.joinpath("config").glob("*.yaml"))[0]
        with open(config_path, "rt", encoding="utf-8") as file:
            config = yaml.safe_load(file)
        dgain_arr = np.array(config["digital_gain"]["gain_array"])

        # read stats from bin files
        for file in path_to_stats_dir.iterdir():
            if file.suffix==".bin":
                # Read file 
                with open(file, "rb")as f:
                    arr = np.fromfile(f, dtype=np.uint16)
                
                if arr.size and update_frames:
                    # create a dataframe with frames coloumn only once 
                    dataframe = pd.DataFrame(list(range(len(arr)-1)), columns=["Frame"])
                    update_frames = False
                
                if not arr.size:
                    print(f"{file.name} file is empty")
                    continue
                
                # Use filename to define the column name
                col_name = (file.name).split("_")[0:2]
                if col_name[-1]=="In": col_name.pop()
                col_name = ("_".join(col_name)).upper()

                # update the AE response value 3 as -1 (signed binary) for underexposed image 
                if col_name == "AE_RESPONSE":
                    for i in range(len(arr)):
                        if arr[i] == 3:
                            arr[i] = -1
           
                if col_name == "DGAIN_INDEX":
                    dataframe[col_name] = arr[0:-1]

                else:
                    dataframe[col_name] = arr[1:]

        # rename the WB gain column names to match the RM
        dataframe = dataframe.rename(columns={"RGAIN":"AWB_RGain", "BGAIN":"AWB_BGain",
                                              "AE_RESPONSE": "AE_Response", "AE_SKEWNESS":"AE_Skewness"})
         
        # define DG_Gain column using DGAIN_INDEX 
        dataframe["DG_Gain"] = dgain_arr[dataframe["DGAIN_INDEX"].values]
        dataframe.drop("DGAIN_INDEX", axis=1, inplace=True)

        # save AE_Skewness, and AWB gains as hex vales
        dataframe["AE_Skewness"] = [hex(val) for val in dataframe["AE_Skewness"]]
        dataframe["AWB_RGain"] = [hex(val) for val in dataframe["AWB_RGain"]]
        dataframe["AWB_BGain"] = [hex(val) for val in dataframe["AWB_BGain"]]

        # save stats in dataframe  
        dataframe.to_csv(f"{path_to_stats_dir}/RTL_Stats_Debug.xlsx", index=False)

        return dataframe
    
    def compare_frame_stats(self, fpga_or_stats_path, rm_stats_path, save_path):
        """Compare the FPGA and RM stats for AWB and AE using two text files
        with respective stats."""

        # read RM stats in a pandas dataframe
        rm_stats_df = self.create_df_from_isp_logs(rm_stats_path)

        if "RTL" in fpga_or_stats_path.name:
            # read RTL stats in a pandas dataframe
            fpga_or_rtl_stats_df = self.create_df_for_rtl_stats(fpga_or_stats_path)
        else:
            # read fpga stats from a text file in a pandas dataframe
            fpga_or_rtl_stats_df = pd.read_csv(fpga_or_stats_path, delimiter=r"\s+")

            # Remove New_DG_Index as this is not associated with the current frame
            fpga_or_rtl_stats_df.drop("New_DG_Gain", axis=1, inplace=True)

        with open(save_path, "a") as file:

            for index, row in rm_stats_df.iterrows():
                for column, value in row.items():
                    # Perform comparison for integer values
                    if column in fpga_or_rtl_stats_df.columns:
                        if isinstance(value, str): 
                            # compare decimal values 
                            match = int(value, 16) == int(fpga_or_rtl_stats_df.at[index, column],16)
                        else:
                            match = value == fpga_or_rtl_stats_df.at[index, column]
                        
                        # print report
                        if not match:
                            print(f"Mismatch: Frame {row['Frame']}, {column}", file=file)
                            print(
                                f"RM: {value}    RTL: {fpga_or_rtl_stats_df.at[index, column]}",
                                file=file,
                            )
                        else:
                            print(f"Match: Frame {row['Frame']}, {column}", file=file)
                            print(
                                f"RM: {value}    RTL: {fpga_or_rtl_stats_df.at[index, column]}",
                                file=file,
                            )
    
    def execute(self, fpga_or_rtl_stats_path=None, rm_stats_path=None, compare_stats_flag=True):

        """Compare arrays followed by comparison of 3A stats."""

        # Get files to be compared
        self.get_filepaths()

        if self.comaprison_is_valid():
            for self.rm_outpath, self.fpga_or_rtl_outpath in zip(
                self.rm_filepaths, self.fpga_or_rtl_filepaths
            ):
                # load the RM output
                self.rm_arr = self.load_rm_arr()
                height, width = self.get_img_size()

                # load the FPGA/RTL array
                self.fpga_or_rtl_arr = self.load_fpga_or_rtl_arr(height, width)

                # remove rows if specified
                if self.remove_rows:
                    (
                        self.rm_arr,
                        self.fpga_or_rtl_arr,
                    ) = utils.remove_rows_for_comparison(
                        self.rm_arr, self.fpga_or_rtl_arr, self.remove_rows
                    )

                # remove border if specified from both arrays
                if self.remove_border:
                    self.rm_arr = utils.remove_arr_border(
                        self.rm_arr, self.remove_border
                    )
                    self.fpga_or_rtl_arr = utils.remove_arr_border(
                        self.fpga_or_rtl_arr, self.remove_border
                    )

                # compare FPGA/RTL and RM output arrays
                self.compare_arrays(
                    self.path_to_rm_results.parent / "Array_comparison_results.txt"
                )

            # compare FPGA/RTL and RM 3A stats if reuqired
            if compare_stats_flag:
                save_as = rm_stats_path.parent / "3A_stats_comparison_results.txt"
                self.compare_frame_stats(fpga_or_rtl_stats_path, rm_stats_path, save_as)
