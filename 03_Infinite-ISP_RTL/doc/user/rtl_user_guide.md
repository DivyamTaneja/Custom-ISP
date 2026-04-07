# User Guide for RTL

## Overview

The `tb_seq_simulation.sv` is the main test bench file. The testbench accepts a single channel raw file where each pixel is stored in `10 bits`. The pixels are stored as one row after the other. ISP can be configured to bypass certain modules and directly pass a `3 channel RGB or YUV` frame to the modules that support three channel inputs (for example CCM, 2DNR etc). For this configuration, 3 separate input files corresponding to each channel are referred to in the testbench. Similar to the raw input case, each pixel is stored in `10 bits`.

## Update TCL-script Parameters

   To use [**tb_automation_script_cyclic.tcl**](./tb_automation_script_cyclic.tcl), set the variables and RTL directory path as defined on top of the automation script. Brief description is as folows:

   | Parameters  | Details                                           | 
   |--------------------|---------------------------------------------------|
   | rtl_repo_path           | Path to InfiniteISP_RTL repository|
   | rgb_inp_en           | Flag to indicate the shape of input array <br> Set to 0 if input is single channel otherwise 1|
   | sourceFolder           | Path to input file for single channel input <br> input binary file directory `tv/input` |
   | sourceFolder_rgb           | Path to directory containing binary files for 3-channel input| 
   | move_to_path           | Path to output directory |       
   | use_py_script           | Flag to indicate the use of python automation script <br> Set to 0 when using independently| 
   | tb_select           | Parameter to select testbench <br> 0: ISP-Lite <br> 1: VIP <br> 2: Sequential |    
   | Frames         | Total number of frames <br> Set to 0 if sequential testbench is not in use <br> Set to 1 for standalone simulation|
   | cyclic         | Flag to enable sequential simulation <br> Set to 0 if sequential testbench is not in use <br> Set to 1 for standalone simulation|

## Update Input File

- Place the input binary file in this directory
  ```sh
  "Infinite-ISP_RTL/tv/input"
  ```
- Rename it with the following name

  In case of raw input
  ```sh
  filename_0.bin
  ```
  In case of 3-channel RGB input
  ```sh
  R_filename_0.bin
  G_filename_0.bin 
  B_filename_0.bin
  ```

## Update Test Bench

- Open the test bench file from here
  ```sh
  "Infinite-ISP_RTL/fpga/vivado/isp_rtl/isp_rtl.srcs/sim_1/new"
  ```
- For complete pipeline simulation use `tb_seq_simulation.sv` file  
- Set the file name without index number and without file extension in the test bench.

  In case of raw input
  ```sh
  Set IN_FILE = filename 
  rgb_inp_en = 0
  ```
  In case of 3-channel RGB input
  ```sh
  Set IN_FILE_R = R_filename 
  Set IN_FILE_G = G_filename 
  Set IN_FILE_B = B_filename 
  rgb_inp_en = 1
  ```

- You can enable/disable the modules by setting their enable signals For example 

  ```sh
  CROP_EN = 1
  ```
  which means the CROP module is enabled in the pipeline.

- Set the sensor width `SNS_WIDTH` and height `SNS_HEIGHT` according to your input image resolution.  
- Change the parameters of the other modules according to requirement.
