This script runs Infinite-ISP on images with two modes:

-  IMAGE PROCESSING
    <br > Single image is processed using the configuration from the selected testbench.
-  VIDEO MODE
   <br> Each image in the dataset is considered as video frame in sequence. All images use the same configuration parameters from the selcted testbench and 3A stats calculated on a frame are applied to the next frame.

**Note:** This file is currently designed to work in combination with the InfiniteISP_Automated_Testing repository. Improvements are needed to enable it to function independently.

## How to Run Standalone Simulation
1. Clone the repo using the command below
```sh
git clone https://github.com/10x-Engineers/Infinite-ISP_RTL.git
```
2. Open the Vivado IDE v2022.1, and open the `isp_rtl.xpr` project
```sh
"<local_path>/Infinite-ISP_RTL/fpga/vivado/isp_rtl"
```
3. In the Tcl Console tab of the IDE, adjust the current working directory to correspond with the directory where the automation script is located. 

Get the present working directory using
```sh
pwd
```
In case project directory is not same as pwd, define the project directory path
```sh
set proj_directory "<local_path>/Infinite-ISP_RTL/fpga/vivado/isp_rtl"
```
where \<local_path> is the absolute path to the local InfiniteISP_RTL directory
```sh
cd $proj_directory
```
4. [**tb_automation_script_cyclic.tcl:**](fpga/vivado/isp_rtl/tb_automation_script_cyclic.tcl) script can be used to run a simulation of passing a RAW frame through the whole ISP pipeline get the output in form of a bin file. The testbench and other related parameters are set by default. Before running the script, set some paths defined in the top section of the script as folows:

    | Parameters | Details                                           | 
    |--------------------|---------------------------------------------------|
    | rtl_repo_path           | Path to InfiniteISP_RTL repository|
    | sourceFolder           | Path to input file for single channel input <br> A test vector is provided in [tv](tv/input), provide the absoulte path of the directory in the script |
    | move_to_path           | Path to output directory |

5. In the Tcl Console, use the following command to run the script and start simulation: <br>
```python
source ./tb_automation_script_cyclic.tcl 
```
6. The simulation will be automatically closed after the frame has been processed. The generated output binary file, RTL_InputFilename.bin, can be accessed in the output directory set in step 4.
     
