"""
File: automated_verification.py
Description: Script to generate and compare test vectors
from Reference Model(RM) to the ones generated from RTL or FPGA
platform of Infinite ISP. 
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""

from pathlib import Path
from testing_modules_classes.generate_test_vectors import (
    generate_rm_test_vectors,
    compare_RM_RTL_results,
    compare_RM_FPGA_results,
)

#############################################################

# generate RM test vectors only
GENERATE_RM_RESULTS = False
TV_CONFIG_PATH = Path("./Tests/tv_config.yml")
#############################################################

# generate and compare RM and RTL results
RM_VS_RTL = True

# Define paths
TV_CONFIG_PATH_RTL = "./Tests/tv_config.yml"
RTL_PATH = Path("/home/user/Infinite-ISP_AutomatedTesting/Infinite-ISP_RTL")
VIVADO_PATH = None

# Set parameters to compare outputs
REMOVE_ROWS = 0
REMOVE_BORDER = [0]
TB_SELECT = 2    
#############################################################

# generate and compare RM and FPGA results
RM_VS_FPGA = False

FPGA_OUTFRAMES = Path("./test_data/burst_capture_test")
TV_CONFIG_PATH_FPGA = Path("./test_data/tv_config_burst_capture.yml")

# To compare consective frames use START_FRAME_NUM and END_FRAME_NUM
# To compare all frames set them both to None
START_FRAME_NUM = None
END_FRAME_NUM = None

REMOVE_ROWS = 0
REMOVE_BORDER = [0]
SENSOR = "AR1335"  # AR1335, OV5647, IMX219
SELECTED_FORMAT = "RGB"  # RGB, YUV
OUTPUT_HEIGHT = 1080
OUTPUT_WIDTH = 1920
LOG_LINE_NUM = 10

#############################################################
# This part of the file should not be modified by the user

if GENERATE_RM_RESULTS:
    generate_rm_test_vectors(TV_CONFIG_PATH)
elif RM_VS_RTL:
    compare_RM_RTL_results(TV_CONFIG_PATH_RTL, RTL_PATH, VIVADO_PATH, REMOVE_ROWS, REMOVE_BORDER, TB_SELECT)
elif RM_VS_FPGA:
    compare_RM_FPGA_results(
        TV_CONFIG_PATH_FPGA,
        FPGA_OUTFRAMES,
        START_FRAME_NUM,
        END_FRAME_NUM,
        REMOVE_ROWS,
        REMOVE_BORDER,
        SENSOR,
        SELECTED_FORMAT,
        OUTPUT_HEIGHT,
        OUTPUT_WIDTH,
        LOG_LINE_NUM,
    )
