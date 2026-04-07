
# Infinite-ISP
Infinite-ISP is a full-stack ISP development platform designed for all aspects of a hardware ISP. It includes a collection of camera pipeline modules written in Python, a fixed-point reference model, an optimized RTL design, an FPGA integration framework and its associated firmware ready for Xilinx® Kria KV260 development board. The platform features a stand-alone Python-based Tuning Tool that allows tuning of ISP parameters for different sensors and applications. Finally, it also offers a software solution for Linux by providing required drivers and a custom application development stack to bring Infinite-ISP to the Linux platforms.


![](doc/assets/Infinite-ISP_Repo_Flow.png)

| Sr.     | Repository name        | Description      | 
|---------| -------------  | ------------- |
| 1  | **[Infinite-ISP_AlgorithmDesign](https://github.com/10x-Engineers/Infinite-ISP)**   | Python based model of the Infinite-ISP pipeline for algorithm development |
| 2  | **[Infinite-ISP_ReferenceModel](https://github.com/10x-Engineers/Infinite-ISP_ReferenceModel)**                      | Python based fixed-point model of the Infinite-ISP pipeline for hardware implementation |
| 3  | **[Infinite-ISP_RTL](https://github.com/10x-Engineers/Infinite-ISP_RTL)** :anchor: | RTL Verilog design of the image signal processor based on the Reference Model |
| 4  | **[Infinite-ISP_AutomatedTesting](https://github.com/10x-Engineers/Infinite-ISP_AutomatedTesting)** | A framework to enable the automated block and multi-block level testing of the image signal processor to ensure a bit accurate design |
| 5  | **FPGA Implementation**  | FPGA implementation of Infinite-ISP on <br>  <ul><li>Xilinx® Kria KV260’s XCK26 Zynq UltraScale + MPSoC **[Infinite-ISP_FPGA_XCK26](https://github.com/10x-Engineers/Infinite-ISP_FPGA_XCK26)** </li></ul>   |
| 6  | **[Infinite-ISP_FPGABinaries](https://github.com/10x-Engineers/Infinite-ISP_FPGABinaries)**         | FPGA binaries (bitstream + firmware executable) for the Xilinx® Kria KV260’s XCK26 Zynq UltraScale + MPSoC|
| 7  | **[Infinite-ISP_TuningTool](https://github.com/10x-Engineers/Infinite-ISP_TuningTool)**                              | Collection of calibration and analysis tools for the Infinite-ISP |
| 8  | **[Infinite-ISP_LinuxCameraStack](https://github.com/10x-Engineers/Infinite-ISP_LinuxCameraStack.git)** | Extending Linux support to Infinite-ISP and the developement of Linux-based camera application stack |

**[Request Access](https://docs.google.com/forms/d/e/1FAIpQLSfOIldU_Gx5h1yQEHjGbazcUu0tUbZBe0h9IrGcGljC5b4I-g/viewform?usp=sharing)** to **Infinite-ISP_RTL, Infinite-ISP_AutomatedTesting** and **Infinite-ISP_FPGA_XCK26** repositories


# Infinite-ISP RTL

Infinite-ISP_RTL is a project that encapsulates the development of RTL for the infinite-ISP (Image Signal Processor). The repository uses [Infinite-ISP_ReferenceModel](https://github.com/10x-Engineers/Infinite-ISP_ReferenceModel) (RM) as the reference and ensures a bit accurate translation of the reference model. This workflow facilitates the integration of expertise in both hardware design and algorithm development. Each block in the RM is mapped to a corresponding Verilog module within the RTL repository. For FPGA integration and enhanced reusability, these modules are categorized into two groups: ISP and VIP.    

![](doc/assets/Infinite-ISP_v1.1-pipeline.png)

ISP RTL pipeline for `Infinite-ISP_RTL v1.0`

## Objectives
Many open-source ISPs are available over the internet. Most of them are developed by individual contributors, each having its strengths. In addition, they are generally software-based and don't have RTL support. This project aims to centralize all the open-source ISP development to a single place enabling the ISP developers to have a single platform to contribute both in algorithm development and the subsequent steps for preparing it for FPGAs and ASICs.

## Dependencies

This project requires `Xilinx® Vivado v2022.1`

For python scripts `Python_3.9.12` is prefered

Some useful packages are listed in the [requirements.txt](requirements.txt) file. 

The project assumes pip package manager as a pre-requisite.

## How to Run Standalone Simulation
1. Clone the repo using the command below
```sh
git clone https://github.com/10x-Engineers/Infinite-ISP_RTL.git
```
2. Open the Vivado IDE v2022.1, and open the `isp_rtl.xpr` project located here
```sh
"<cloned_repo_userpath>/Infinite-ISP_RTL/fpga/vivado/isp_rtl"
```
3. In the Tcl Console tab of the IDE, adjust the current working directory to correspond with the directory where the automation script is located. 

Get the present working directory using
```sh
pwd
```
In case project directory is not same as pwd, define the project directory path
```sh
set proj_directory "<cloned_repo_userpath>/Infinite-ISP_RTL/fpga/vivado/isp_rtl"
```
where \<cloned_repo_userpath> is the absolute path to the local InfiniteISP_RTL directory
```sh
cd $proj_directory
```
4. [**tb_automation_script_cyclic.tcl**](fpga/vivado/isp_rtl/tb_automation_script_cyclic.tcl) is used to simulate a RAW frame through the whole ISP pipeline to get the output in form of a bin file. The testbench and other related parameters are set by default.

5. A test vector is provided in the input [directory](tv/input).

6. In the Tcl Console, use the following command to run the script and start simulation: <br>
```python
source ./tb_automation_script_cyclic.tcl 
```
7. The simulation will be automatically closed after the frame has been processed. The generated output binary file, RTL_InputFilename.bin, can be accessed in the output [directory](tv/output).

## Directory Structure

- The directory structure of the repo is as follows
```plaintext
Main Directory(Infinite-ISP_RTL)
│
├── fpga
│   └── vivado
│       └── isp_rtl
│           └── isp_rtl.xpr
│
├── hw
│   └── rtl
│
├── sim
│   └── tb
│
├── tv
    ├── input
    └── RTL_out
```
* **fpga** contains a Vivado 2022.1 project for RTL development
* **hw** contains the RTL source files of all the modules
* **sim** houses different testbenches in the project
* **tv** should be used to manage the tect vectors

## Resource Utilization

   Below are the resource utilization tables compiled for Xilinx® Kria KV260 Development Board using Xilinx® Vivado IDE v2022.1.

    
   **Resource utilization for ISP (2048x1536 resolution):**
   
   | Block Name &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;                          | LUT     | FF     | BRAM  | DSP   |
   | ------------------- | :---------: | :---------: | :---------: | :---------: |
   | Crop                |  159    | 144    | 0     | 0     |
   | DPC                 |  652    | 642    | 4     | 0     |
   | BLC                 |  117    | 120    | 0     | 4     |
   | OECF                |  37     | 62     | 2     | 0     |
   | DG                  |  250    | 17     | 0     | 1     |
   | BNR                 |  10087  | 6567   | 20    | 25    |
   | WB                  |  33     | 44     | 0     | 1     |
   | Demosaic            |  739    | 628    | 4     | 0     |
   | AE                  |  2308   | 2242   | 0     | 5     |
   | AWB                 |  803    | 922    | 1     | 0     |
   | CCM                 |  136    | 263    | 0     | 9     |
   | GC                  |  31     | 67     | 1.5   | 0     |
   | CSC                 |  281    | 387    | 0     | 13    |
   | SHARP               |  2217   | 2815   | 8     | 82    |
   | 2DNR                |  23210  | 4403   | 8     | 0     |
   | isp_top             |  40988  | 19509  | 48.5  | 140   |
   
   **Resource utilization for VIP (2048x1536 resolution):**
   
   | Block Name &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;                          | LUT     | FF     | BRAM  | DSP   |
   | ------------------- | :---------: | :---------: | :---------: | :---------: |
   | RGBC                | 388     | 231    | 0     | 0     |
   | IRC                 | 124     | 42     | 0     | 0     |
   | Scale               | 381     | 184    | 0     | 0     |
   | OSD                 | 1021    | 532    | 1     | 0     |
   | YUV Conv            | 31      | 54     | 0     | 0     |
   | vip_top             | 1983    | 1251   | 1     | 0     |

   **Resource utilization for ISP-Pipeline (2048x1536 resolution):**
   
   | Block Name &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;                          | LUT     | FF     | BRAM  | DSP   |
   | ------------------- | :---------: | :---------: | :---------: | :---------: |
   | isp_top + vip_top   | 42971   | 20760  | 49.5  | 140    |

## FAQs
1. **Where are the HW/RTL files located?**

   The [isp](hw/rtl/isp) and [vip](hw/rtl/vip) directories contain the subdirectories by the names of different modules inside them. Each subdirectory contains the Verilog source file of the corresponding module. Furthermore, [new](fpga/vivado/isp_rtl/isp_rtl.srcs/sources_1/new) contains all the design files for each module.

2. **What is the difference between ISP and VIP?**

    The whole pipeline comprises both ISP and VIP modules. Input stream processed through the ISP can go to more than 1 destination. Video Processing (VIP) encapsulates some modules that can be tuned based on a particular output destination. For example, for display at a monitor, we may configure VIP differently as compared to what we do for compression with a VCU. 

3. **What is the main test bench? What type of input files are acceptable to it?**

   The `tb_seq_simulation.sv` is the main test bench file. The testbench accepts a single channel raw file where each pixel is stored in `10 bits`. The pixels are stored as one row after the other. ISP can be configured to bypass certain modules and directly pass a 3-channel RGB or YUV frame to the modules that support three-channel inputs (for example CCM, 2DNR, etc). For this configuration, 3 separate input files corresponding to each channel are referred to in the testbench.

4. **What parameters can be modified in the test bench?**
 
   A detailed description of the ISP parameters and ports can be found in the user guide that can be found [here](doc/user/rtl_user_guide.md)

5. **How to visualize the outputs?**

   To visualize the outputs, you can use this [script](script/isp_output_bin_to_isp_output_png.py) by setting the file name and file path.

## How to Contribute

To contribute to Infinite ISP, follow these steps from [here](doc/CONTRIBUTIONS.md) 

## License 
This project is licensed under Apache 2.0 (see [LICENSE](LICENSE) file).

## Acknowledgments
- The Infinite-ISP_RTL project started of from the inspiration of [bxinquan/zynqmp_cam_isp_demo](https://github.com/bxinquan/zynqmp_cam_isp_demo.git)
