"""
File: preprocessing.py
Description: Class to preprocess dumps from from FPGA platform
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""

from pathlib import Path
from shutil import copy2, rmtree
import re
import pandas as pd
import numpy as np

from testing_modules_classes.utils_save_rm import num_tags


class Preprocess:

    """Preprocess the files dumped from FPGA platform."""

    def __init__(self, data_path, sensor, sel_format, out_h, out_w):
        self.data_path = Path(data_path)
        self.sensor = sensor
        self.sel_format = sel_format
        self.out_height = out_h
        self.out_width = out_w
        self.get_sensor_info()

    def get_sensor_info(self):
        """Get sensor information based on the supported sensors."""

        if self.sensor == "AR1335":
            self.height, self.width = 1536, 2048
            self.bits, self.bayer = 10, "GRBG"
            self.min_val = 29
            self.max_val = 31
        elif self.sensor == "OV5647":
            self.height, self.width = 1944, 2592
            self.bits, self.bayer = 10, "BGGR"
            self.min_val = 14
            self.max_val = 16
        elif self.sensor == "IMX219":
            self.height, self.width = 1152, 1992
            self.bits, self.bayer = 10, "RGGB"
            self.min_val = 19
            self.max_val = 21    
        else:
            print("Unsupported sensor")
            exit()

    def sensor_bin_to_sensor_raw(self, raw_path):

        """Converts the image sensor memory dumps (.bin) of
        RAW Burst Capture from the FPGA Platform to
        Bayer RAW frames (.raw) containing valid pixel
        data.
        The function loops over multiple scenes and replaces
        the binary files with raw files."""

        raw_paths = []
        for scene_dir in raw_path.iterdir():
            if scene_dir.is_dir():
                for subdir in scene_dir.iterdir():
                    if subdir.is_dir() and "RAW" in subdir.name:
                        raw_paths.append(subdir)

        # Images are stored in the form of rows where the size of each row in bytes
        # should be a multiple of 256, each such row size is called 'stride'
        # For raw10 format, 3 pixels are packed into 4 bytes
        stride = (
            np.floor(np.floor(np.floor((self.width + 2) / 3) * 4 + 256 - 1) / 256) * 256
        )
        stride = stride.astype(np.uint16)
        pixels_in_stride = int((stride / 4) * 3)

        for scene_path in raw_paths:
            # Look for raw files to check if the data needs processing
            scene_raw_files = list(scene_path.glob("*.raw"))
            scene_bin_files = list(scene_path.glob("*.bin"))

            if len(scene_raw_files) != len(scene_bin_files):
                start, end = 1, len(scene_bin_files)
                scene_name = scene_bin_files[0].name.split("_")[1]

                for index in range(start, end + 1):
                    # reading the dumped binary file
                    filename = (
                        "RAW_"
                        + scene_name
                        + "_"
                        + str(self.width)
                        + "x"
                        + str(self.height)
                        + "_"
                        + str(self.bits)
                        + "bits_"
                        + self.bayer
                        + "_"
                        + str(index)
                        + ".bin"
                    )
                    filepath = scene_path / filename
                    print(
                        "Processing "
                        + scene_path.parent.name
                        + " RAW"
                        + str(index)
                        + " ..."
                    )
                    with open(filepath, "rb") as file:
                        # read the contents of the file into a new array
                        arr = np.fromfile(file, dtype=np.uint8)

                    # Reshape the array into groups of 4 elements
                    grouped_array = arr.reshape(-1, 4)
                    flipped_array = np.flip(grouped_array, axis=1)
                    result_list = []
                    for inner_array in flipped_array:
                        # Convert each element to binary and concatenate
                        binary_concatenated = "".join(
                            [format(x, "08b") for x in inner_array]
                        )
                        result_list.append(
                            (
                                int(binary_concatenated[22:32], 2),
                                int(binary_concatenated[12:22], 2),
                                int(binary_concatenated[2:12], 2),
                            )
                        )
                    img = (
                        np.array(result_list)
                        .reshape((self.height, pixels_in_stride))[:, 0 : self.width]
                        .astype(np.uint16)
                    )

                    # dumping a .raw file for inf_isp
                    filename = filename[:-4]
                    extension = ".raw"

                    with open(
                        "{}{}".format(str(scene_path / filename), extension), "wb"
                    ) as file:
                        img.tofile(file)

    def rev_fpga_bin(self):

        """Converts multiple ISP output memory dumps (.bin)
        from the FPGA Platform to corresponding output
        reversing the order since the file that came from
        FPGA is BGR/YUV BGR/YUV BGR/YUV and so on."""

        isp_out_paths = []
        for scene_dir in self.data_path.iterdir():
            if scene_dir.is_dir():
                for subdir in scene_dir.iterdir():
                    if subdir.is_dir() and "ISPout" in subdir.name:
                        isp_out_paths.append(subdir)

            # create a new dierctory to save the proocessed data
            Path(scene_dir / "processed_fpga_output").mkdir(parents=True, exist_ok=True)

        # Images are stored in the form of rows where the size of each row in bytes
        # should be a multiple of 256, each such row size is called 'stride'
        stride = np.floor(np.floor(np.floor((self.out_width * 3 + 255) / 256)) * 256)
        stride = stride.astype(np.uint16)

        for scene_path in isp_out_paths:
            # Look for processed files to check if the data needs processing
            proc_files = list(
                (scene_path.parent / "processed_fpga_output").glob("*.bin")
            )
            scene_bin_files = list(scene_path.iterdir())
            if len(proc_files) != len(scene_bin_files):
                start, end = 1, len(scene_bin_files)
                scene_name = scene_bin_files[0].name.split("_")[1]

                for iter_num in range(start, end + 1):
                    # repalce the first number in the filename as per the iteration number
                    filename = (
                        self.sel_format
                        + "_"
                        + scene_name
                        + "_"
                        + str(self.width)
                        + "x"
                        + str(self.height)
                        + "_"
                        + str(self.bits)
                        + "bits_"
                        + self.bayer
                        + "_"
                        + str(iter_num)
                        + ".bin"
                    )
                    print(
                        "Processing "
                        + scene_path.parent.name
                        + " BIN"
                        + str(iter_num)
                        + " ..."
                    )
                    with open(scene_path / filename, "rb") as file:
                        arr = np.fromfile(file, dtype=np.uint8)
                    file.close()

                    arr = np.reshape(arr, (self.out_height, stride))
                    # print(arr.shape)

                    arr_trun = arr[:, 0 : self.out_width * 3]
                    # print(arr_trun.shape)

                    # flatten the shape
                    arr_flat = arr_trun.flatten()
                    arr_flat_u16 = arr_flat.astype(np.uint16)
                    arr_corrected = np.zeros(arr_flat_u16.shape, dtype=np.uint16)

                    # reversing the order since the file that came from
                    # FPGA is BGR/YUV BGR/YUV BGR/YUV ...
                    arr_corrected[0::3] = arr_flat[2::3]
                    arr_corrected[1::3] = arr_flat[1::3]
                    arr_corrected[2::3] = arr_flat[0::3]

                    # dumping the strides removed binary file in the FPGA_Bin directory
                    arr_corrected.tofile(
                        scene_path.parent / "processed_fpga_output" / filename
                    )


class DataValidityChecks:
    """Checks to test the validity of the dataset"""

    def __init__(
        self,
        data_path,
        config_manager,
        min_val,
        max_val,
        line_num,
        start_fr_num=None,
        end_fr_num=None,
    ):
        self.data_path = Path(data_path)
        self.min_val = min_val
        self.max_val = max_val
        self.line_num = line_num
        self.start_frame_num = start_fr_num
        self.end_frame_num = end_fr_num
        self.new_raw_path = Path(data_path)  # used to process consective frames
        self.config_manager = config_manager

    def fpga_dir_is_valid(self):
        """
        This function checks if the FPGA results are placed correctly.
        Each scene should have a the following structure.
        Scene
        ├── ISPout (with FPGA output)
        ├── RAW    (with .bin input files for GM)
        ├── Stats_Debug.txt (with 3A stats from FPGA)
        └── PrintfLogs.txt (with interrupt information)
        The directory is said to be a valid directory if
        contains equal numer of raw files, binary files
        (fpga output) and number of rows in the text file
        with 3A stats.
        """

        for scene in self.data_path.iterdir():
            # List the directory content
            scene_content = [file.name for file in scene.iterdir()]

            if (
                "RAW" in scene_content
                and "ISPout" in scene_content
                and "Stats_Debug.txt" in scene_content
            ):
                # read the text file with stats
                stats_df = pd.read_csv(scene / "Stats_Debug.txt", delimiter=r"\s+")

                if self.start_frame_num is None or self.end_frame_num is None:
                    # compare all frames
                    # count all raw files in RAW directory
                    num_raw_files = len(list((scene / "RAW").glob("*.raw")))

                    # count all bin files in ISPout directory
                    num_bin_files = len(list((scene / "ISPout").glob("*.bin")))

                    # count the number of rows
                    number_of_frame_stats = stats_df.shape[0]

                    if num_bin_files == num_raw_files == number_of_frame_stats:
                        continue
                    else:
                        # Extra stats are given
                        if num_raw_files <= number_of_frame_stats:
                            # Look for stats corresponding to each frame
                            for raw_file in (scene / "RAW").iterdir():
                                # get frame num
                                frame_num = num_tags(raw_file.name)
                                frame_stats_exist = (
                                    frame_num in stats_df["Frame"].values
                                )
                                if not frame_stats_exist:
                                    self.print_msg(f"Stats not found in {scene.name}!")
                        else:
                            self.print_msg(
                                f"Insufficient information to compare all frames in {scene.name}!"
                            )
                else:
                    # To compare consective frames
                    # look for frames from num start_frame_num to end_frame_num
                    if self.start_frame_num <= self.end_frame_num:
                        for frame_num in range(
                            self.start_frame_num, self.end_frame_num + 1, 1
                        ):
                            num_raw_files = len(
                                list((scene / "RAW").glob(f"*{frame_num}.raw"))
                            )
                            num_bin_files = len(
                                list((scene / "ISPout").glob(f"*{frame_num}.bin"))
                            )
                            frame_stats_exist = frame_num in stats_df["Frame"].values

                            if (
                                num_raw_files != num_bin_files != 1
                                or not frame_stats_exist
                            ):
                                if num_raw_files == 0 or num_bin_files == 0:
                                    self.print_msg(
                                        f"Specified frames not found in {scene.name}!"
                                    )
                                else:
                                    self.print_msg(f"Stats not found in {scene.name}!")
                    else:
                        self.print_msg(
                            "START_FRAME_NUM should be less than END_FRAME_NUM!"
                        )
            else:
                self.print_msg(f"Invalid {scene.name} directory structure!")

        return True

    def extract_numbers(self,line):
        """Function to extract numbers from a string"""
        return [int(num) for num in re.findall(r"\d+", line)]

    def raw_isvalid(self):
        """This function checks the validity of the raw files based
        on the interupt information."""
        isvalid = False

        # Iterate through all folders in the current directory
        for folder_path in self.data_path.iterdir():

            # Check if the item in the directory is a folder
            if folder_path.is_dir():
                logs_file_path = folder_path / "Printf_Logs.txt"

                # Check if logs.txt exists in the current folder
                if logs_file_path.exists():
                    with open(logs_file_path, "r") as file:
                        lines = file.readlines()

                        # Ensure the file has at least 10 lines
                        if len(lines) >= self.line_num:
                            tenth_line = lines[
                                self.line_num - 1
                            ].strip()  # Index 9 corresponds to the 10th line (0-indexed)

                            # Extract numbers from the line
                            numbers = self.extract_numbers(tenth_line)

                            # Extract the last six numbers
                            last_six_values = numbers[-6:]

                            # Assign the last six values to separate integer variables if
                            # there are at least six values
                            if len(last_six_values) >= 6:
                                var1, var2, var3, var4, var5, var6 = last_six_values
                                if (
                                    (var1 < self.min_val)
                                    | (var1 > self.max_val)
                                    | (var2 < self.min_val)
                                    | (var2 > self.max_val)
                                    | (var3 < self.min_val)
                                    | (var3 > self.max_val)
                                    | (var4 < self.min_val)
                                    | (var4 > self.max_val)
                                    | (var5 < self.min_val)
                                    | (var5 > self.max_val)
                                    | (var6 < self.min_val)
                                    | (var6 > self.max_val)
                                ):
                                    print("Error in the folder:", folder_path.name)
                                    return False

                                else:
                                    print("Succesful Run for folder:", folder_path.name)
                                    isvalid = True
                            else:
                                print("Folder:", folder_path.name)
                                print(
                                    "Insufficient data to extract last six values in",
                                    logs_file_path,
                                )
                                return False
                        else:
                            print(
                                f"Not enough lines in text file for {folder_path.name}"
                            )
                            return False
                else:
                    print(f"Printf_Logs File not found in {folder_path.name}!")
                    isvalid = True

        return isvalid

    def get_consective_frames(self, path):
        """Extract paths to a subset of consective frames from the given dataset."""

        subset_paths = []
        get_frames = [
            num for num in range(self.start_frame_num, self.end_frame_num + 1, 1)
        ]

        if self.start_frame_num <= self.end_frame_num:
            for file_path in (path / "RAW").iterdir():
                # get frame num from filename
                frame_num = num_tags(file_path.name)
                if frame_num in get_frames:
                    subset_paths.append(file_path)
        else:
            self.print_msg("START_FRAME_NUM should be less than END_FRAME_NUM!")
        return subset_paths

    def move_raw_data(self):
        """If a subset of provided raw data is required to be processed, move
        that subset to a separate sub directory named Burst_Capture_RAW in the
        current working directory

        Burst_Capture_RAW
          ├── Scene1
                └── RAW
          .
          .
          .
          └── Scene2
                └── RAW
        """

        self.new_raw_path = Path("./Burst_Capture_RAW")
        for scene in self.data_path.iterdir():
            raw_path = self.new_raw_path / scene.name / "RAW"
            # if path exists delete dir
            if raw_path.exists():
                rmtree(raw_path)
            # create new dir
            raw_path.mkdir(parents=True, exist_ok=False)
            subset_paths = self.get_consective_frames(scene)
            for file_path in subset_paths:
                try:
                    copy2(file_path, raw_path / file_path.name)
                except FileNotFoundError:
                    self.print_msg(f"{file_path.name} not found!")

        # update the datapath in tv_config
        print("Resetting datapath in tv_config to process consective frames")
        self.config_manager.automation_config["dataset_path"] = "./" + str(raw_path)

    def restore_state(self):
        """Restore state by deleting the created directory Burst_Capture_RAW after 
        the execution of the script."""
        if self.new_raw_path.exists() and self.new_raw_path!=self.data_path:
            rmtree(self.new_raw_path)

    def apply_checks(self):
        """Apply the checks on the given dataset to ensure accurate comparison."""
        self.process_consective_frames = self.start_frame_num and self.end_frame_num

        # Move the frames to be processed in a sub directory in in_frames
        if self.process_consective_frames:
            self.move_raw_data()

        valid_raw = self.raw_isvalid()
        self.fpga_dir_is_valid()
        is_3a_enabled = self.is_3a_enabled()

        # Enable 3A modules in tv_config if not enbaled
        if not is_3a_enabled:
            self.config_manager.enable_3a()

        if not valid_raw:
            self.print_msg("Invaid Raw files!")

    def print_msg(self, msg):
        """Print the given message and exit."""
        print(msg)
        exit()

    def is_3a_enabled(self):
        """Check if 3A modules and video mode is enabled or not"""

        vid_mode_enabled = self.config_manager.video_mode
        wb_enabled = (
            self.config_manager.wbal["is_enable"]
            or "white_balance" in self.config_manager.dut
        )
        awb_enabled = (
            self.config_manager.awb["is_enable"]
            or "auto_white_balance" in self.config_manager.dut
        )
        ae_enabled = (
            self.config_manager.aex["is_enable"]
            or "auto_exposure" in self.config_manager.dut
        )

        return vid_mode_enabled and ae_enabled and awb_enabled and wb_enabled
