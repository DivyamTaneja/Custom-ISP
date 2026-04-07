"""
File: save_rm_results.py
Description: Class to generate test vectors from Reference_Model
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""

import sys

import os
from pathlib import Path
import numpy as np
from testing_modules_classes.config_manager import ConfigManager
import testing_modules_classes.utils_save_rm as utils

# add parent path to system path to import infinite_isp
sys.path.extend(["./Infinite-ISP_ReferenceModel"])
import infinite_isp


class SaveRMResults:

    """Generate test vectors with reference model"""

    def __init__(self, tv_config_path):

        """Load the tv_config file"""
        self.auto_config_path = tv_config_path

    def get_parameters(self):
        """Create ConfigManager object and load the parameters from the tv_config file."""

        self.config_manager = ConfigManager(self.auto_config_path)
        self.config_manager.load_tv_config()
        self.save_path = self.config_manager.get_save_path()

        # save_tv_config
        self.config_manager.save_config(
            self.save_path / "tv_config.yml", save_tv_config=True
        )

    def dut_is_valid(self, ref_lst, sub_lst):
        """This function checks the order of the ennteries of SUB_LST w.r.t
        REF_LST. Returns True if SUB_LST entries are in the same order as
        REF_LST, False otherwise."""

        # get indices w.r.t reference list of each entry in sub list
        dut_idx = []
        for entry in sub_lst:
            if entry in ref_lst:
                dut_idx.append(ref_lst.index(entry))

        dut_array = np.array(dut_idx)

        # compute differences of the consective indices
        differences = np.diff(dut_array)

        # The list is in ascending order if all differences are non-negative.
        return np.all(differences >= 0)

    def get_raw_data(self):
        """Get the list of raw filenames from the datapath and sort them
        if video mode is enabled."""

        # Get the list of all raw files in the DATASET_PATH
        data_path = self.config_manager.dataset_path
        self.raw_filenames = [
            filepath.name
            for filepath in data_path.iterdir()
            if filepath.suffix == ".raw"
        ]

        if self.config_manager.video_mode:
            # Sort the filenames according to the numerical tag
            self.raw_filenames = sorted(self.raw_filenames, key=utils.num_tags)

    def process_single_frame(self):
        """Run infinite ISP pipeline on each raw file using image specific config
        (if provided in the dataset) or default config (set in tv_config)."""

        # create and infinite_isp object
        inf_isp = infinite_isp.InfiniteISP(
            self.config_manager.dataset_path, self.config_manager.config_path
        )

        for raw_filename in self.raw_filenames:
            config_file = self.config_manager.config_path.name

            raw_path_object = Path(raw_filename)
            config_file = raw_path_object.stem + "-configs.yml"

            # look for image-specific config file in dataset_path and update
            # the config path accordingly
            self.search_img_config(config_file)

            # load and update config file
            config = inf_isp.load_config(self.config_manager.config_path)
            inf_isp.raw_file = raw_filename
            self.config_manager.load_infisp_config(config)
            self.config_manager.update_config_wrt_tvconfig()
            # update platform after updating modules to ensure rgb_out flag 
            # gets updated correctly
            self.config_manager.set_platform(raw_filename)

            # set path to save the results
            inf_isp.set_save_paths(self.save_path)

            # Execute pipeline
            with open(
                self.save_path / "isp_pipeline_log.txt", "a", encoding="utf-8"
            ) as text_file:
                sys.stdout = text_file
                inf_isp.execute()
                sys.stdout = sys.__stdout__

        self.reset_sys_path(["./Infinite-ISP_ReferenceModel"])

    def video_processing(self):
        """Execute Infinite ISP in video mode using the config file
        set in tv_config."""

        # create and infinite_isp object
        inf_isp = infinite_isp.InfiniteISP(
            self.config_manager.dataset_path, self.config_manager.config_path
        )

        # set path to save the results
        inf_isp.set_save_paths(self.save_path)

        # load and update config file
        config = inf_isp.load_config(self.config_manager.config_path)
        self.config_manager.load_infisp_config(config)
        self.config_manager.set_platform(self.raw_filenames[0])
        self.config_manager.update_config_wrt_tvconfig()

        for raw_filename in self.raw_filenames:

            # update the raw filename
            inf_isp.raw_file = raw_filename

            # Execute pipeline
            with open(
                self.save_path / "isp_pipeline_log.txt", "a", encoding="utf-8"
            ) as text_file:
                sys.stdout = text_file
                inf_isp.execute()
                sys.stdout = sys.__stdout__

                # load 3A stats
                inf_isp.load_3a_statistics()

        self.reset_sys_path(["./Infinite-ISP_ReferenceModel"])

    def search_img_config(self, config_file):
        """Look for image-specific config file in dataset_path and
        update the config_path accordinly."""

        # check if the config file exists in the DATASET_PATH
        if utils.find_files(config_file, self.config_manager.dataset_path):
            print(f"File {config_file} found.")
            self.config_manager.config_path = Path(
                self.config_manager.dataset_path
            ).joinpath(config_file)
        else:
            # use given config if image-specific config file is not found
            self.config_manager.config_path = Path(
                self.config_manager.automation_config["config_path"]
            )

    def save_results(self):
        """Save results in a separate directory with datetime stamp.
        Results
        ├── out_frames
        ├── RM_out
        ├── input (input files to run RTL simulation)
        ├── config
        ├── isp_pipeline_log.txt
        ├── tv_config.yml
        └── outputs of modules in DUT (is save_all_dut_out flag is enabled)
        """

        # rename output files of the previous module to DUT as "In_" to identify these files
        # as input to DUT files
        if "crop" in self.config_manager.dut:
            utils.rename_files(self.save_path, "Inpipeline_crop_")
        else:
            utils.rename_files(
                self.save_path, "Out_" + self.config_manager.input_module + "_"
            )

        # restructure the directory
        utils.restructure_dir(self.save_path, self.config_manager.last_mod_in_dut)

        # convert the saved numpy arrays to bin files
        utils.get_input_tv(self.save_path)

        # Remove empty folder andrename results folder with datetime stamp
        folder_name = self.config_manager.folder_name
        os.rename(self.save_path, f"./test_vectors/{folder_name}")

    def reset_sys_path(self, paths):
        """Remove the given paths from sys path."""
        # Remove path from sys path
        for path in paths:
            sys.path.remove(path)
