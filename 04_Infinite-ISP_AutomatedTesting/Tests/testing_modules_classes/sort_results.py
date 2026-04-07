"""This script sort the results by creating directories for each image. 
The directory contains the config file, output png file and the compared arrays."""

import os
from pathlib import Path
import shutil

# This directory would have two folders 
# 1) ISP-lite results
# 2)VIP results

main_dir_path = Path("D:/Maria/ISP verfivation on sythetic data/synthetic_imgs")

for dir in os.listdir(main_dir_path):
    folder_path = Path(main_dir_path).joinpath(dir)
    foldertag = str(folder_path).split("-")[-1]
    config_path = folder_path.joinpath("config")
    out_frames_path = folder_path.joinpath("out_frames")
    compared_files_path = folder_path.joinpath("files_for_comparison")
    input_to_rtl = folder_path.joinpath("input_for_RTL")

    file_names = [file.split("_")[0] for file in os.listdir(config_path)]
    
    # create directories with image names
    for f_name in file_names:
        img_dir = main_dir_path.joinpath(f_name)
        img_dir.mkdir(parents=True, exist_ok=True)

       
        # copy the config file from vip run
        img_config = [file for file in os.listdir(config_path) if f_name in file][0]
        shutil.copy(config_path.joinpath(img_config), img_dir.joinpath(img_config))

        # copy the output png file from vip run
        img_png = [file for file in os.listdir(out_frames_path) if f_name in file][0]
        shutil.copy(out_frames_path.joinpath(img_png), img_dir.joinpath(foldertag+"_"+img_png))

        
        # copy the compared gm and rtl results
        img_arrays = [file for file in os.listdir(compared_files_path) if f_name in file]
        for img_arr in img_arrays:
            shutil.copy(compared_files_path.joinpath(img_arr), img_dir.joinpath(img_arr)) 


""" 
        # copy the binary file used as input to RTL
        img_bin = [file for file in os.listdir(input_to_rtl) if f_name in file and file[-4:]==".bin"]
        for bin_file in img_bin:
            shutil.copy(input_to_rtl.joinpath(bin_file), img_dir.joinpath(bin_file))


    # move the verilog, yaml and text files in the main folder    
    isp_log_file = folder_path.joinpath("isp_pipeline_log.txt")
    shutil.copy(isp_log_file, main_dir_path.joinpath(f"{foldertag}_isp_pipeline_log.txt"))

    isp_top_file = folder_path.joinpath("tb_isp_top.v")
    shutil.copy(isp_top_file, main_dir_path.joinpath(f"{foldertag}_tb_isp_top.v"))

    vip_top_file = folder_path.joinpath("tb_vip_top.v")
    shutil.copy(vip_top_file, main_dir_path.joinpath(f"{foldertag}_tb_vip_top.v"))

    tv_config_file = folder_path.joinpath("tv_config.yml")
    shutil.copy(tv_config_file, main_dir_path.joinpath(f"{foldertag}_tv_config.yml"))
    """
