"""
File: generate_test_vectors.py
Description: Functions to generate and compare test vectors
from Reference Model(RM) to the ones generated from RTL or FPGA
platform of Infinite ISP. 
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""

from testing_modules_classes.save_rm_results import SaveRMResults
from testing_modules_classes.save_rtl_results import SaveRTLResults
from testing_modules_classes.compare_output import CompareResults
from testing_modules_classes.preprocessing import Preprocess, DataValidityChecks
from testing_modules_classes.config_manager import ConfigManager
from pathlib import Path

def generate_rm_test_vectors(tv_config_path):
    """
    Function to generate test vectors using SaveRMResults class.
    """
    # create a SAVE_RM_RESULTS object
    save_rm_res = SaveRMResults(tv_config_path)
    save_rm_res.get_parameters()

    # Extract raw files from dataset and run pipeline
    save_rm_res.get_raw_data()
    if save_rm_res.config_manager.video_mode:
        save_rm_res.video_processing()
    else:
        save_rm_res.process_single_frame()

    save_rm_res.save_results()
    print(f"RM Test Vectors Generated in {save_rm_res.save_path.name}!!")

    return save_rm_res.save_path

def compare_RM_RTL_results(tv_config_path, rtl_path, vivado_path, rem_rows, rem_border, tb_tag):
    """Function to generate and compare RM and RTL results"""

    # generate RM results
    rm_results_path = generate_rm_test_vectors(tv_config_path)

    # generate RTL results
    rtl_results = SaveRTLResults(rtl_path, rm_results_path, rem_rows, rem_border, tb_tag, vivado_path)
    rtl_results.execute()

    # compare results
    compare_stats_flag = rtl_results.config_manager.video_mode
    rm_stats_path = rm_results_path/ "isp_pipeline_log.txt"
    rtl_stats_path = rm_results_path/ "RTL_stats"
    compare_results = CompareResults(rm_results_path/"RTL_out", rm_results_path/"RM_out", rem_rows, rem_border)
    compare_results.execute(rtl_stats_path, rm_stats_path, compare_stats_flag)
    
    print(f"RTL comparison report generated in {rm_results_path.name}!!")
    return rm_results_path

def compare_RM_FPGA_results(tv_config_path, fpga_outframes, start_frame_num, end_frame_num, rem_rows, rem_border, sensor, sel_format, out_height, out_width, log_line_num):
    """Function to generate RM results and compare them with FPGA results"""
    
    # Create Preprocess object preprocess data
    preproc = Preprocess(
        fpga_outframes, sensor, sel_format, out_height, out_width
    )

    # Create ConfigManager object to modify config files
    config_manager = ConfigManager(tv_config_path)
    config_manager.load_tv_config()

    # Create DataValidityChecks object to check the validity of the dataset before processing
    validity_checks = DataValidityChecks(
        fpga_outframes,
        config_manager,
        preproc.min_val,
        preproc.max_val,
        log_line_num,
        start_frame_num,
        end_frame_num,
    )
    validity_checks.apply_checks()

    # convert the image sensor memory dumps (.bin) from the FPGA Platform
    # to Bayer RAW frames (.raw)
    preproc.sensor_bin_to_sensor_raw(validity_checks.new_raw_path)

    # Converts multiple ISP output memory dumps (.bin) from the FPGA Platform
    # to corresponding output reversing the order
    preproc.rev_fpga_bin()

    # Loop over scenes
    for scene in fpga_outframes.iterdir():
        if scene.is_dir():
            fpga_bin_path = scene / "processed_fpga_output"

            # update WB gains and the Digital Gain in config file
            config_manager.update_config_for_scene(
                config_manager.config_path, scene / "Stats_Debug.txt"
            )

            # update datapath in tv_config according to curr dir
            config_manager.update_datapath(
                tv_config_path, scene.name
            )

            # Generate test vectors using SaveRMResults class
            print(f"Executing Pipeline on {scene.name}...")

            rm_results_path = generate_rm_test_vectors(tv_config_path)

            # create CompareResults object to compare FPGA/RTL and RM output
            print("Comparing results...")

            compare_results = CompareResults(
                fpga_bin_path,
                f"{rm_results_path}/RM_out/",
                rem_rows,
                rem_border,
            )

            fpga_stats_path = scene / "Stats_Debug.txt"
            rm_stats_path = Path(f"{rm_results_path}/isp_pipeline_log.txt")
            compare_results.execute(fpga_stats_path, rm_stats_path)

            # update FOLDER_NAME to include FPGA scene information
            rm_results_path = Path(f"{rm_results_path}").rename(
                f"{rm_results_path}_{scene.name}"
            )
    config_manager.restore_config(tv_config_path)
    validity_checks.restore_state()

    print(f"FPGA comparison report generated in {rm_results_path.name}!!")
    return rm_results_path
   
