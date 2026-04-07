# Infinite-ISP
Infinite-ISP is a full-stack ISP development platform designed for all aspects of a hardware ISP. It includes a collection of camera pipeline modules written in Python, a fixed-point reference model, an optimized RTL design, an FPGA integration framework and its associated firmware ready for Xilinx® Kria KV260 development board. The platform features a stand-alone Python-based Tuning Tool that allows tuning of ISP parameters for different sensors and applications. Finally, it also offers a software solution for Linux by providing required drivers and a custom application development stack to bring Infinite-ISP to the Linux platforms.


![](doc/assets/Infinite-ISP_Repo_Flow.png)

| Sr.     | Repository name        | Description      | 
|---------| -------------  | ------------- |
| 1  | **[Infinite-ISP_AlgorithmDesign](https://github.com/10x-Engineers/Infinite-ISP)**   | Python based model of the Infinite-ISP pipeline for algorithm development |
| 2  | **[Infinite-ISP_ReferenceModel](https://github.com/10x-Engineers/Infinite-ISP_ReferenceModel)**                      | Python based fixed-point model of the Infinite-ISP pipeline for hardware implementation |
| 3  | **[Infinite-ISP_RTL](https://github.com/10x-Engineers/Infinite-ISP_RTL)**  | RTL Verilog design of the image signal processor based on the Reference Model |
| 4  | **[Infinite-ISP_AutomatedTesting](https://github.com/10x-Engineers/Infinite-ISP_AutomatedTesting)** :anchor:  | A framework to enable the automated block and multi-block level testing of the image signal processor to ensure a bit accurate design |
| 5  | **FPGA Implementation** | FPGA implementation of Infinite-ISP on <br>  <ul><li>Xilinx® Kria KV260’s XCK26 Zynq UltraScale + MPSoC **[Infinite-ISP_FPGA_XCK26](https://github.com/10x-Engineers/Infinite-ISP_FPGA_XCK26)** </li></ul>   |
| 6  | **[Infinite-ISP_FPGABinaries](https://github.com/10x-Engineers/Infinite-ISP_FPGABinaries)**         | FPGA binaries (bitstream + firmware executable) for the Xilinx® Kria KV260’s XCK26 Zynq UltraScale + MPSoC|
| 7  | **[Infinite-ISP_TuningTool](https://github.com/10x-Engineers/Infinite-ISP_TuningTool)**                              | Collection of calibration and analysis tools for the Infinite-ISP |
| 8  | **[Infinite-ISP_LinuxCameraStack](https://github.com/10x-Engineers/Infinite-ISP_LinuxCameraStack.git)** | Extending Linux support to Infinite-ISP and the developement of Linux-based camera application stack |

**[Request Access](https://docs.google.com/forms/d/e/1FAIpQLSfOIldU_Gx5h1yQEHjGbazcUu0tUbZBe0h9IrGcGljC5b4I-g/viewform?usp=sharing)** to **Infinite-ISP_RTL, Infinite-ISP_AutomatedTesting** and **Infinite-ISP_FPGA_XCK26** repositories

# Automated Testing for Infinite-ISP
The Automated Testing repository is designed to streamline the testing and debugging process of Infinite-ISP. It includes a configuration file (tv_config.yml) that allows for customization of automation settings. The script provides comprehensive analysis of the Device Under Test (DUT), which can be a single module or a sequence of modules. It returns input to the DUT as well as its output, which can be in the form of a numpy array or a PNG image. The configuration file contains specific details and parameters for the automated script, enabling efficient and effective testing and debugging of the Infinite-ISP.

## Setting up repo
Run the following commmands to initialize and update submodules
```python
git submodule init
git submodule update --init --recursive
```


## How to Run?

Follow the following steps to run the automated testing:

1. Set automation preferences through [tv_config.yml](tv_config.yml).

2. Set the user defined parameters in the script [automated_verification.py](automated_verification.py) and run it.

## Automation Configuration Parameters

The configuration file [tv_config.yml](tv_config.yml) plays a crucial role in the automated script, allowing users to customize and control the various parameters of the Infinite-ISP for optimal testing and debugging. By utilizing this configuration file, users can effortlessly modify the Infinite-ISP settings without the need to manually enable or disable individual modules within the default configuration. Below are the detailed configuration parameters for the script:

| Parameters | Details                                           | 
|--------------------|---------------------------------------------------|
| dataset_path           | Path to the dataset <br> Testing is done on all raw images using respective config files provided in the mentioned folder | 
| config_path           | Path to the config file for dataset images <br> This file is used only if image-specific config file is not found |    
| dut         | Device Under Test <br> It can be single module or set of modules in sequence. Details of how to set DUT are below   |
| is_enable         | Flag to enable non-default modules   |
| is_save         | Flag to save the test vector for default modules  | 

### DUT

The DUT (Device Under Test) refers to the specific module or set of modules that are being tested. The DUT can be any of the following modules:

1. crop
2. dead_pixel_correction
3. black_level_correction
4. oecf
5. digital_gain
6. bayer_noise_reduction
7. white_balance
8. demosaic
9. color_correction_matrix
10. gamma_correction
11. color_space_conversion
12. 2d_noise_reduction
13. rgb_conversion
14. invalid_region_crop
15. scale
16. yuv_conversion_format

When specifying the DUT (Device Under Test), it is important to use the exact names from the provided list. The DUT can be defined in two ways:

1. Single Module: The DUT can be any individual module from the list above, such as "demosaic" or "scale"

2. Multiple Modules in Sequence: When testing multiple modules in sequence, it is crucial to follow the specified order. For example, "crop, white_balance, scale" would be a valid sequence. However, "white_balance" cannot precede the "digital_gain" in the DUT list.

By accurately matching the DUT name to the provided list, it is ensured that the correct modules are being tested, either individually or in the specified order, while considering any dependencies between the modules.

### Default Automation Config Parameters

The aforementioned parameters are intrinsic to the automated script, while the remaining configuration parameters are sourced from the given config. During automated testing, these parameters take precedence over the given script, allowing for their replacement and utilization. Once the testing is completed, the given config is restored to ensure consistency and proper functioning of the system. This approach enables a seamless integration of the automated scripts with the given configuration, providing reliable and efficient testing capabilities.

1. platform:
  <br> - save_lut: True
  <br> - is_debug: True
  <br> - save_format: npy or both
  <br> - render_3a: False 

2. For non-default modules in DUT list: 
 <br> - is_enable: True
 <br> - is_save: True

 ## Results

 After automated script execution, results are stored in a folder in [test_vectors](/test_vectors) with a name that includes Time-Stamp and DUT. The final result folder contains:

 1. Input-Output results (numpy-array and png-image) for each DUT.
 2. Final output of Infinite-ISP
 3. Configuration files of Infinite-ISP
 4. Configuration file of automation script.
 5. Logs for ISP-Pipeline execution.
 4. exel sheets with 3A stats (only in case of RTL and FPGA comparison)
 5. Comparison logs for array comparison
 6. Comparison logs for 3A stats comparison

## Automated comparison of the generated TVs with RTL results
The script [automated_verification.py](automated_verification.py) can be used to compare the generated test vectors with RTL results. Follow the steps below for verification:

1. Set the tv_config file as explained above 
2. Enable the RM_VS_RTL flag in the script automated_verification.py and set the following variables in the same block. 

| Parameters | Details                                           | 
|--------------------|---------------------------------------------------|
| RTL_PATH           | Absolute path to the RTL main directory | 
|VIVADO_PATH | Path to files used to launch vivado <br> Set to None unless the script requires you to set in manually|
| REMOVE_ROWS           | To crop rows of the output image| 
|REMOVE_BORDER     | To crop equal border of the output image | 
|TB_SELECT| Tag to select the testbench <br> Select from [0, 1, 2] | 

3. Run automated_verification.py 

## Automated comparison of the generated TVs with FPGA results

The script [automated_verification.py](automated_verification.py) can be used to compare the generated test vectors with FPGA results. Once the user has placed the FPGA results and defined the respective paths in python script, automated_verification.py can be executed to perform pixelwise comparison of the results. Follow the steps below for verification:
 
- Place the data folder dumped from FPGA and the respective configuration file in Tests directory
- The directory structure should be as follows
```plaintext
Main Directory
│
├── Scene_1
│   ├── ISPout (with FPGA output)
│   ├── RAW    (with .bin input files for RM)
│   ├── Stats_Debug.txt (with 3A stats from FPGA)
|   └── PrintfLogs.txt (with interrupt information)
|
├── Scene_2
    ├── ISPout 
    ├── RAW    
    ├── Stats_Debug.txt 
    └── PrintfLogs.txt 
```
- All scenes should have the exact structure and file names as given above.
- Set variables in tv_config

| Parameters | Details                                           | 
|--------------------|---------------------------------------------------|
| dataset_path           | Relative path (with main Automated Testing repo directory as the current working directory) to the raw files for the first scene <br> The scene name is automically updated by the script | 
| config_path           | Relative path (with main repo directory as the current working directory) to the config file |
|video_mode   | Set this flag to True while using the burst_capture_verification.py|
|save_all_dut_output| Flag to save the intermediate files|    
| dut         | Device Under Test <br> It can be single module or set of modules|
| is_enable         | Flag to enable non-default modules   |
| is_save         | Flag to save the test vector for default modules   |

- Enable the RM_VS_FPGA flag in the script automated_verification.py and set the following variables in the same block.

| Parameters | Details                                           | 
|--------------------|---------------------------------------------------|
| FPGA_OUTFRAMES           | Path (relative or absolute) to the main directory containing files dumped from the FPGA platform | 
| REMOVE_ROWS           | To crop rows of the output image| 
|REMOVE_BORDER     | To crop equal border of the output image | 
|SENSOR | Sensor used to dump files with FPGA Platform. <br> Select from: "AR1335" or "OV5647" or "IMX219"|
|SELECTED_FORMAT| Format of the dumped output files <br> Select from: "RGB" or "YUV" 
|OUTPUT_HEIGHT | Height of the FPGA output image 
|OUTPUT_WIDTH | Width of the FPGA output image
|LOG_LINE_NUM | Line number used to check the validity of raw files from the printed logs containg  interrupt information| 
- Run automated_verification.py

## License 
This project is licensed under Apache 2.0 (see [LICENSE](LICENSE) file).

## Contact
For any inquiries or feedback, feel free to reach out.

Email: isp@10xengineers.ai

Website: http://www.10xengineers.ai

LinkedIn: https://www.linkedin.com/company/10x-engineers/

