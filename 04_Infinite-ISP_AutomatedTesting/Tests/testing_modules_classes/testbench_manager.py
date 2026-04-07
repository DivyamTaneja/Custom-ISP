"""
File: test_bench_manager.py
Description: Class to save and update the testbench files
(sytem verilog files) and tcl files
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""
import re
from pathlib import Path
from fxpmath import Fxp
import numpy as np
import ast
from testing_modules_classes.config_manager import ConfigManager

class TestbenchManager:
    def __init__(self, rtl_repo_path, tb_select_tag, ref_config_path, save_a_copy, rm_results_path):
        self.rtl_repo_path = rtl_repo_path
        self.tb_select = tb_select_tag
        self.ref_config_path = ref_config_path
        self.tb_path = Path(self.get_tb_path())
        self.save_file = save_a_copy
        self.rm_res_path = rm_results_path
        self.lut_path = self.rtl_repo_path/"fpga/vivado/isp_rtl/isp_rtl.sim/sim_1/behav/xsim"
    
    def load_rm_logs(self):
        """Read the text file with Reference model logs."""
        
        rm_log_filepath = Path(f"{self.rm_res_path}/isp_pipeline_log.txt")

        # read file
        with open(rm_log_filepath, "r", encoding="utf-8") as file:
            self.rm_log_file = file.read()

    def load_ref_config(self):
        """Load the reference configuration file using ConfigManager"""
        self.ref_config_manager = ConfigManager(self.rm_res_path/"tv_config.yml")
        self.ref_config_manager.load_tv_config()
        self.ref_config_manager.load_infisp_config(self.ref_config_path)
        self.ref_config = self.ref_config_manager.img_config
        self.tv_config = self.ref_config_manager.automation_config

    def get_tb_path(self):
        """Set the testbench file path according to the tb_select_tag.
        0: tb_isp_top.v  
        1: tb_vip_top.v
        2: tb_seq_simulation"""

        if self.tb_select==0:
            tb_path  = self.rtl_repo_path/"fpga/vivado/isp_rtl/isp_rtl.srcs/sim_1/new/tb_isp_top.v"
        elif self.tb_select==1:
            tb_path  = self.rtl_repo_path/"fpga/vivado/isp_rtl/isp_rtl.srcs/sim_1/new/tb_vip_top.v"

        elif self.tb_select==2:
            tb_path  = self.rtl_repo_path/"fpga/vivado/isp_rtl/isp_rtl.srcs/sim_1/new/tb_seq_simulation.sv"
        else:
            print("Invalid input for tb_select. Select from [0,1,2].")
            exit() 
        print(f"Updating {Path(tb_path).name}...")        
        return tb_path
    
    def load_testbench(self):
        """Read testbench file"""
        with open(self.tb_path, "r", encoding="utf-8") as file:
            self.tb_contents = file.read()

    def get_approximate(self, decimal, register_bits, frac_precision_bits):
        """
        Returns Fixed Float Approximation of a decimal
        """
        fixed_float = Fxp(decimal, False, register_bits, frac_precision_bits)
        return fixed_float(), fixed_float.bin()

    def module_name_mapping(self, vip):
        """returns two lists with module name is the testbench and their
        corresponding key in the reference config file."""
        if vip:
            m_keys = ["rgb_conversion", "invalid_region_crop", "on_screen_display", "scale", "yuv_conversion_format"]
            m_nametags_tb = ["RGBC", "IRC", "OSD",  "SCALE", "YUVConvFormat"]

        else:    
            m_keys = [
                "crop",
                "dead_pixel_correction",
                "black_level_correction",
                "oecf",
                "digital_gain",
                "bayer_noise_reduction",
                "white_balance",
                "demosaic",
                "color_correction_matrix",
                "gamma_correction",
                "color_space_conversion",
                "sharpen",
                "2d_noise_reduction",
                "auto_exposure",
                "auto_white_balance",
            ]

            m_nametags_tb = [
                "CROP",
                "DPC",
                "BLC",
                "OECF",
                "DGAIN",
                "BNR",
                "WB",
                "DEMOSAIC",
                "CCM",
                "GAMMA",
                "CSC",
                "SHARP",
                "NR2D",
                "AE",
                "AWB",
                ]
        
            

        return m_keys, m_nametags_tb

    def map_parameters(self, tb_var_name, value, text, dot_all_flag = False):
        """Update the value of the given tb_var_name in the given text."""
        
        place_colon = False if ";" in str(value) else True
        if place_colon:
            replace_with = f"localparam {tb_var_name} = {str(value)};"
        else:
            replace_with = f"localparam {tb_var_name} = {str(value)}"

        if dot_all_flag:
            text = re.sub(
                    fr"localparam {tb_var_name}\s=*\s*.*?;",
                    replace_with,
                    text,
                    flags = re.DOTALL)
        else:
            text = re.sub(
                fr"localparam {tb_var_name}\s=*\s*.*;",
                replace_with,
                text,
                )    
                    
        self.no_match_note(fr"localparam {tb_var_name}\s=*\s*.*;", text, tb_var_name, dot_all_flag)

        return text
    
    def no_match_note(self, pattern, text, variable_name, dot_all_flag=False):
        """Print a message for user if the pattern is not found
        in the text indicating that the given module might not
        be updated properly by the automation script."""

        if dot_all_flag:
            match = re.search(pattern, text, flags=re.DOTALL)
        else:
            match = re.search(pattern, text)
        if not match:
            print(f"No match found! {variable_name} not updated in testbench.")

    def map_tb_sensor_info(self):
        """Update the parameters related to sensor information in testbench."""
        if self.tb_select in [0,2]:
            # update image height, width, bit depth and bayer pattern
            height, width = self.ref_config["sensor_info"]["height"], self.ref_config["sensor_info"]["width"]
            bayer_pattern = self.ref_config["sensor_info"]["bayer_pattern"]
            
            self.tb_contents = self.map_parameters("SNS_WIDTH", width, self.tb_contents)
            self.tb_contents = self.map_parameters("SNS_HEIGHT", height, self.tb_contents)
            self.tb_contents = self.map_parameters("CROP_WIDTH", width, self.tb_contents)
            self.tb_contents = self.map_parameters("CROP_HEIGHT", height, self.tb_contents)

            self.bpp = self.ref_config["sensor_info"]["bit_depth"]
            self.tb_contents = self.map_parameters("BITS", self.bpp, self.tb_contents)
            
            if bayer_pattern == "rggb":
                self.tb_contents = self.map_parameters("BAYER", 0, self.tb_contents)

            elif bayer_pattern == "grbg":
                self.tb_contents = self.map_parameters("BAYER", 1, self.tb_contents)

            elif bayer_pattern == "gbrg":
                self.tb_contents = self.map_parameters("BAYER", 2, self.tb_contents)

            elif bayer_pattern == "bggr":
                self.tb_contents = self.map_parameters("BAYER", 3, self.tb_contents)

            # update number of frames
            if self.tb_select == 2:
                frames = self.ref_config["platform"]["total_frames"]
                self.tb_contents = self.map_parameters("NUM_SEQ_FRAMES", frames, self.tb_contents)

    def map_tb_enable_flags(self, vip=False):
        """Update enable flags in testbench based on DUT list"""

        # get module name mapping in reference config and testbench
        m_names_config, m_names_tb = self.module_name_mapping(vip)
        dut = self.ref_config["platform"]["dut"]

        for m_conf, m_tb in zip(m_names_config, m_names_tb):

            # Enable only if the module is under test
            enable = 1 if m_conf in dut else 0

            # Replac the old value with the new value
            self.tb_contents = self.map_parameters(f"{m_tb}_EN", enable, self.tb_contents)

    def save_testbench(self):
        """Save a copy of the updated testbench in the rm_results directory."""
        if self.save_file:
            # save a copy of the used testbench file along with results
            with open(
                self.rm_res_path/self.tb_path.name,
                "w",
                encoding="utf-8",
                ) as tb_file:
                tb_file.write(self.tb_contents)

    def insert_tabs(self, text):
        "Add tabs in the begining of every new line in TEXT."
        # Define the regular expression pattern to match newline characters
        pattern = r"(?<=\n)"

        # Define the replacement string with 9 tabs
        replacement = r"\t\t\t\t\t\t\t\t\t"

        # Use re.sub() to replace newline characters with 9 tabs
        result = re.sub(pattern, replacement, text)
        return result

    def create_bin_file(self, numbers, path, filename):
        """This function writes the LUT in a text file."""
        extension = ".txt"
        save_path = Path(path).joinpath(Path(filename + extension))
        with open(save_path, "w", encoding="utf-8") as file:
            # write the array to the file
            for num in range(0, numbers.shape[1]):
                # convert the number to its binary representation
                binary = bin(numbers[0][num])[2:].zfill(16)
                file.write(binary)
                file.write("\n")  
   
    def get_awb_params(self, text, bitdepth):
        """This function extracts the awb parameters for tb file
        updation using the saved log file."""
        
        pattern_awb = r"-\s+AWB\s+-\s+Underexposed Pixel Limit\s+=\s+(\d+)"
        match_awb = re.search(pattern_awb, text)

        if match_awb:
            underexposed_limit = ast.literal_eval(re.search(r"\d+", match_awb[0]).group())
        else:
            underexposed_limit = 0
            print(f"Pattern not found. Setting AWB Underexposed Pixel Limit to {underexposed_limit}")

        pattern_awb = r"-\s+AWB\s+-\s+Overexposed Pixel Limit\s+=\s+(\d+)"
        match_awb = re.search(pattern_awb, text)

        if match_awb:
            overexposed_limit = ast.literal_eval(re.search(r"\d+", match_awb[0]).group())
        else:
            overexposed_limit = 2**bitdepth - 1
            print(f"Pattern not found. Setting AWB Overexposed Pixel Limit to {overexposed_limit}")

        return underexposed_limit, overexposed_limit
    
    def get_idx_shift(self, dut, module):
        """
        This function computes the shift in AWB parameters based on DUT.
        The shift is required for the following 4 modules:
        DPC: 2
        Demosaic: 2
        BNR: 6
        """
        
        shift = 0
        if "dead_pixel_correction" in dut:
            shift+=2
        
        if "bayer_noise_reduction" in dut:
            shift+=6

        # As AWB is placed after BNR demosaic will not effect AWB 
        if module=="awb":
            return shift        
        
        if "demosaic" in dut:
            shift+=2
        
        return shift

    def create_coeff_file(self, numbers, filename, weight_bits):
        """
        Creating file for coefficients
        """
        extension = ".txt"
        coeff = "{"
        # write the array to the file
        if len(numbers.shape) == 2:
            for n_ind in range(0, numbers.shape[0]):
                for m_ind in range(0, numbers.shape[1]):
                    # convert the number to its binary representation
                    coeff = (
                        coeff
                        + "{"
                        + str(weight_bits)
                        + "'d"
                        + str(int(numbers[n_ind, m_ind]))
                        + "},"
                    )
                coeff = coeff + "\n"
            coeff = coeff[:-2]
            coeff = coeff + "};"
        else:
            for m_ind in range(0, numbers.shape[0]):
                # convert the number to its binary representation
                coeff = (
                    coeff + "{" + str(weight_bits) + "'d" + str(int(numbers[m_ind])) + "},"
                )
            coeff = coeff[:-1]
            coeff = coeff + "};"
        with open("{}{}".format(filename, extension), "w") as fil:
            fil.write(coeff)
        return coeff
    
    def get_irc_params(self, text):
        """This function extracts the IRC parameters for tb file
        updation using the saved log file."""

        # get irc starting indices
        substr_height_idx = re.search(r"IRC - .*height index.*=\s+\d+", text)
        substr_width_idx = re.search(r"IRC - .*width index.*=\s+\d+", text)
        
        if substr_height_idx and substr_width_idx:
            height_idx = int(re.search(r"\d+", substr_height_idx.group()).group())
            width_idx = int(re.search(r"\d+", substr_width_idx.group()).group())
        else:
            print("IRC did not get executed correctly in GM, check isp_pipeline_log.txt in Results directory.")
            exit()
        return width_idx, height_idx
    
    def get_scale_params(self, text):
        """This function extracts the scale parameters for tb file
        updation using the saved log file."""

        # get scale factors
        pattern_sf = r"Scale - .+\(\d+, \d+\):\s+\(\d+, \d+\)"
        match_sf = re.search(pattern_sf, text)

        if match_sf:
            sf_h, sf_w = ast.literal_eval(re.search(r"\(\d+, \d+\)", match_sf[0]).group())
        else:
            sf_h, sf_w = 0, 0
            print(f"Pattern not found. Setting scale factors to {sf_h, sf_w}")

        # get size of cropped image
        pattern_crop = r"Scale - .*cropping.*\(\d+, \d+\):\s+\(\d+, \d+\)"
        match_crop = re.search(pattern_crop, text)

        if match_crop:
            height, width = (540, 640)
        elif match_sf:
            height, width = ast.literal_eval(re.findall(r"\(\d+, \d+\)", match_sf[0])[1])
        else:
            height, width = 0, 0
            print(f"Pattern not found. Setting image dim to {height, width}")
            
        return sf_h, sf_w, height, width

    def get_osd_params(self, array):
        """convert each value in the array into hexadecimal and
        return the concatenated strings"""
        
        lst = []
        for val in array:
            lst.append(format(val, '02x'))
        return lst[0]+lst[1]+lst[2]

    def update_testbench(self, dut):
        """This function uses regex to update the testbench file located
        at the given PATH using the config file used to  generate infinite
        ISP results."""
        
        # update sensor info in testbench
        self.map_tb_sensor_info()
        # update enbale flags in testbench
        self.map_tb_enable_flags()

            ###################################
        # update configurable parameters for each module
        # crop
        crop_parm = self.ref_config["crop"]
        if "crop" in dut:
            new_height = crop_parm["new_height"]
            new_width = crop_parm["new_width"]

            self.tb_contents = self.map_parameters("CROP_WIDTH", new_width, self.tb_contents)
            self.tb_contents = self.map_parameters("CROP_HEIGHT", new_height, self.tb_contents)

            ###################################
        # DPC
        dpc = self.ref_config["dead_pixel_correction"]
        if "dead_pixel_correction" in dut:
            # update DPC threshold
            self.tb_contents = self.map_parameters("DPC_THRESHOLD", dpc['dp_threshold'], self.tb_contents)

            ###################################
        # BLC
        blc = self.ref_config["black_level_correction"]
        if "black_level_correction" in dut:
            # update is_Linear flag and offsets
            self.tb_contents = self.map_parameters("LINEAR_EN", int(blc['is_linear']), self.tb_contents)
            self.tb_contents = self.map_parameters("BLC_R", blc['r_offset'], self.tb_contents)
            self.tb_contents = self.map_parameters("BLC_GR", blc['gr_offset'], self.tb_contents)
            self.tb_contents = self.map_parameters("BLC_GB", blc['gb_offset'], self.tb_contents)
            self.tb_contents = self.map_parameters("BLC_B", blc['b_offset'], self.tb_contents)

            # use the binary format of the fixed point approximation for
            # linearization factors
            _, lin_factor = self.get_approximate(
                ((2**self.bpp) - 1) / (blc["r_sat"] - blc["r_offset"]), 16, 14
            )
            self.tb_contents = self.map_parameters("LINEAR_R", f"16'b{lin_factor}", self.tb_contents)

            _, lin_factor = self.get_approximate(
                ((2**self.bpp) - 1) / (blc["gr_sat"] - blc["gr_offset"]), 16, 14
            )
            self.tb_contents = self.map_parameters("LINEAR_GR", f"16'b{lin_factor}", self.tb_contents)


            _, lin_factor = self.get_approximate(
                ((2**self.bpp) - 1) / (blc["gb_sat"] - blc["gb_offset"]), 16, 14
            )
            self.tb_contents = self.map_parameters("LINEAR_GB", f"16'b{lin_factor}", self.tb_contents)

            _, lin_factor = self.get_approximate(
                ((2**self.bpp) - 1) / (blc["b_sat"] - blc["b_offset"]), 16, 14
            )
            self.tb_contents = self.map_parameters("LINEAR_B", f"16'b{lin_factor}", self.tb_contents)

            ###################################
        # OECF
        oecf = self.ref_config["oecf"]
        if "oecf" in dut:
            oecf_lut = np.array(oecf["r_lut"])
            oecf_lut = np.reshape(oecf_lut, (1, oecf_lut.shape[0]))
            # save LUT as a text file
            self.create_bin_file(oecf_lut, self.lut_path, "OECF_B_LUT_INIT")
            self.create_bin_file(oecf_lut, self.lut_path, "OECF_GR_LUT_INIT")
            self.create_bin_file(oecf_lut, self.lut_path, "OECF_GB_LUT_INIT")
            self.create_bin_file(oecf_lut, self.lut_path, "OECF_R_LUT_INIT")
        # Digital gain
        ###################################
        digital_gain = self.ref_config["digital_gain"]
        if "digital_gain" in dut:
            self.tb_contents = self.map_parameters("DGAIN_ISMANUAL", int(not(digital_gain['is_auto'])), self.tb_contents)

            dg_save_path = "./coefficients/DG"
            Path(dg_save_path).mkdir(parents=True, exist_ok=True)
            gain_array = self.create_coeff_file(
                np.array(digital_gain["gain_array"][::-1]),
                Path(dg_save_path).joinpath("gain_array.txt"),
                8,
            )
            self.tb_contents = self.map_parameters("DGAIN_ARRAY", gain_array, self.tb_contents)
            self.tb_contents = self.map_parameters("DGAIN_MAN_INDEX", digital_gain['current_gain'], self.tb_contents)

            ###################################
        # BNR
        bnr = self.ref_config["bayer_noise_reduction"]
        if "bayer_noise_reduction" in dut:
            # get params
            r_std_s, g_std_s, b_std_s = (
                bnr["r_std_dev_s"],
                bnr["g_std_dev_s"],
                bnr["b_std_dev_s"],
            )
            r_std_r, g_std_r, b_std_r = (
                bnr["r_std_dev_r"],
                bnr["g_std_dev_r"],
                bnr["b_std_dev_r"],
            )
            # set text file paths
            r_ker_5x5_path = (
                f"./coefficients/BNR/s_kern5x5_{r_std_s}R.txt"
            )
            g_ker_5x5_path = (
                f"./coefficients/BNR/s_kern5x5_{g_std_s}G.txt"
            )
            b_ker_5x5_path = (
                f"./coefficients/BNR/s_kern5x5_{b_std_s}B.txt"
            )
            
            # read text files
            with open(r_ker_5x5_path, "r", encoding="utf-8") as file:
                r_ker_5x5 = file.read()
            with open(g_ker_5x5_path, "r", encoding="utf-8") as file:
                g_ker_5x5 = file.read()
            with open(b_ker_5x5_path, "r", encoding="utf-8") as file:
                b_ker_5x5 = file.read()
            
            # modify text file content to match tb file content
            r_ker_5x5 = self.insert_tabs(r_ker_5x5)
            g_ker_5x5 = self.insert_tabs(g_ker_5x5)
            b_ker_5x5 = self.insert_tabs(b_ker_5x5)
            
            # update params in tb file
            self.tb_contents = self.map_parameters("BNR_SPACE_KERNEL_R", r_ker_5x5, self.tb_contents, dot_all_flag=True)
            self.tb_contents = self.map_parameters("BNR_SPACE_KERNEL_G", g_ker_5x5, self.tb_contents, dot_all_flag=True)
            self.tb_contents = self.map_parameters("BNR_SPACE_KERNEL_B", b_ker_5x5, self.tb_contents, dot_all_flag=True)

            for channel, val in [("R", r_std_r), ("G", g_std_r), ("B", b_std_r)]:
                bnr_path = "./coefficients/BNR"
                diff_path = Path(bnr_path).joinpath(f"color_curve_diff_{val}{channel}.txt")
                weight_path = Path(bnr_path).joinpath(f"color_curve_weights_{val}{channel}.txt")
                with open(diff_path, "r", encoding="utf-8") as file:
                    diff = file.read()
                with open(weight_path, "r", encoding="utf-8") as file:
                    weights = file.read()

                self.tb_contents = self.map_parameters(rf"BNR_COLOR_CURVE_X_{channel}", diff, self.tb_contents)
                self.tb_contents = self.map_parameters(rf"BNR_COLOR_CURVE_Y_{channel}", weights, self.tb_contents)

                ###################################
        # WB
        white_balance = self.ref_config["white_balance"]
        if "white_balance" in dut:
            # use the binary format of the fixed float approximation of the gains
            _, redgain_bin = self.get_approximate(white_balance["r_gain"], 12, 8)
            self.tb_contents = self.map_parameters("WB_RGAIN", f"12'b{redgain_bin}", self.tb_contents)

            _, bluegain_bin = self.get_approximate(white_balance["b_gain"], 12, 8)
            self.tb_contents = self.map_parameters("WB_BGAIN", f"12'b{bluegain_bin}", self.tb_contents)
            

            ###################################
        # CCM
        ccm = self.ref_config["color_correction_matrix"]
        if "color_correction_matrix" in dut:
            corr_matrix = np.concatenate(
                [ccm["corrected_red"], ccm["corrected_green"], ccm["corrected_blue"]],
                axis=0,
            )
            tb_tags = ["RR", "RG", "RB", "GR", "GG", "GB", "BR", "BG", "BB"]
            for entry, tag in zip(corr_matrix.flatten(), tb_tags):
                if entry < 0:
                    # For negative values
                    self.tb_contents = self.map_parameters(rf"CCM_{tag}", f"-1*(16'd{-entry})", self.tb_contents)
                else:
                    # For positive values
                    self.tb_contents = self.map_parameters(rf"CCM_{tag}", f"16'd{entry}", self.tb_contents)

                    ###################################
        # Gamma correction
        gamma = self.ref_config["gamma_correction"]
        if "gamma_correction" in dut:
            gamma_lut = np.array(gamma[f"gamma_lut_{self.bpp}"])
            gamma_lut = np.reshape(gamma_lut, (1, gamma_lut.shape[0]))
            # save LUT as a text file
            self.create_bin_file(gamma_lut, self.lut_path, "GAMMA_R_LUT_INIT")
            self.create_bin_file(gamma_lut, self.lut_path, "GAMMA_G_LUT_INIT")
            self.create_bin_file(gamma_lut, self.lut_path, "GAMMA_B_LUT_INIT")
            ###################################

        # Color Space Conversion
        csc = self.ref_config["color_space_conversion"]
        if "color_space_conversion" in dut:
            self.tb_contents = self.map_parameters("CSC_CONV_STD", f"2'd{csc['conv_standard']}", self.tb_contents)

            ###################################

        # Sharpening
        sharp = self.ref_config["sharpen"]
        if "sharpen" in dut:
            _, sharpen_strength_bin = self.get_approximate(sharp["sharpen_strength"], 12, 10)
            self.tb_contents = self.map_parameters("SHARPEN_STRENGTH", f"12'b{sharpen_strength_bin}", self.tb_contents)

            # set text file paths for kernel
            luma_kernel_path = (
                f"./coefficients/SHARP/luma_kernel.txt"
            )

            # read text files
            with open(luma_kernel_path, "r", encoding="utf-8") as file:
                luma_kernel_9x9 = file.read()

            # modify text file content to match tb file content
            luma_kernel_9x9 = self.insert_tabs(luma_kernel_9x9)

            # update params in tb file
            self.tb_contents = self.map_parameters("LUMA_KERNEL", luma_kernel_9x9, self.tb_contents, dot_all_flag=True)

           ##################################

        # 2DNR
        if "2d_noise_reduction" in dut:
            wts_path = (
                "./coefficients/2DNR/color_curve_weights.txt"
            )
            diff_path = (
                "./coefficients/2DNR/color_curve_diff.txt"
            )
            # read text files
            with open(wts_path, "r", encoding="utf-8") as file:
                wts = file.read()
            with open(diff_path, "r", encoding="utf-8") as file:
                diff = file.read()
            # update params in tb file
            self.tb_contents = self.map_parameters("NR2D_DIFF", diff, self.tb_contents, dot_all_flag=True)
            self.tb_contents = self.map_parameters("NR2D_WEIGHT", wts, self.tb_contents, dot_all_flag=True)
            
            ###################################
        # AE
        ae = self.ref_config["auto_exposure"]
        if "auto_exposure" in dut:
            shift = self.get_idx_shift(dut, "ae")
            self.tb_contents = self.map_parameters("AE_CROP_TOP", ae['stats_window_offset'][0]+shift, self.tb_contents)

            bottom_idx = ae['stats_window_offset'][1]-shift
            if bottom_idx < 0:
                print(f"Got negative value after subtracting the shift of {shift}. Redefine AE offset window in config file.")
                exit()
            self.tb_contents = self.map_parameters("AE_CROP_BOTTOM", bottom_idx, self.tb_contents)

            self.tb_contents = self.map_parameters("AE_CROP_LEFT", ae['stats_window_offset'][2], self.tb_contents)

            self.tb_contents = self.map_parameters("AE_CROP_RIGHT", ae['stats_window_offset'][3], self.tb_contents)

            self.tb_contents = self.map_parameters("CENTRE_ILLUMINANCE", ae['center_illuminance'], self.tb_contents)

            _, skewness = self.get_approximate(ae['histogram_skewness'], 16, 8)
            self.tb_contents = self.map_parameters("SKEWNESS", int(skewness, 2), self.tb_contents)

            ###################################
        # AWB
        awb = self.ref_config["auto_white_balance"]
        if "auto_white_balance" in dut:

            shift = self.get_idx_shift(dut, "awb")
            self.tb_contents = self.map_parameters("AWB_CROP_TOP", awb['stats_window_offset'][0] + shift, self.tb_contents)

            bottom_idx = awb['stats_window_offset'][1] - shift
            if bottom_idx < 0:
                print(f"Got negative value after subtracting the shift of {shift}. Redefine AWB offset window in config file.")
                exit()
            self.tb_contents = self.map_parameters("AWB_CROP_BOTTOM", bottom_idx, self.tb_contents)

            self.tb_contents = self.map_parameters("AWB_CROP_LEFT", awb['stats_window_offset'][2], self.tb_contents)

            self.tb_contents = self.map_parameters("AWB_CROP_RIGHT", awb['stats_window_offset'][3], self.tb_contents)

            underexposed_limit, overexposed_limit = self.get_awb_params(self.rm_log_file, self.bpp)

            self.tb_contents = self.map_parameters("AWB_UNDEREXPOSED_LIMIT", underexposed_limit, self.tb_contents)
            self.tb_contents = self.map_parameters("AWB_OVEREXPOSED_LIMIT", overexposed_limit, self.tb_contents)
            
    def update_vip_testbench(self, dut):
        """This function uses regex to update the testbench file located
        at the given PATH using the config file used to generate infinite
        ISP results."""

        self.map_tb_enable_flags(vip=True)

        # update image height, width, bit depth and bayer pattern (only for vip testbench)
        height, width = self.ref_config["sensor_info"]["height"], self.ref_config["sensor_info"]["width"]
        self.tb_contents = re.sub(
            r"localparam WIDTH\s*\=\s*\d+", f"localparam WIDTH = {width}", self.tb_contents
        )
        self.tb_contents = re.sub(
            r"localparam HEIGHT\s*\=\s*\d+", f"localparam HEIGHT = {height}", self.tb_contents
        )
        
        # update conversion standard for color_space_conversion
        conv_std = self.ref_config["color_space_conversion"]["conv_standard"]
        self.tb_contents = self.map_parameters("IN_CONV_STANDARD", conv_std, self.tb_contents)

        
        ###################################
        # update configurable parameters for each module
        # Invalid region crop
        irc_parms = self.ref_config["invalid_region_crop"]
        if "invalid_region_crop" in dut:
            
            # update IRC params from log file
            width_start_idx, height_start_idx = self.get_irc_params(self.rm_log_file)
            crop_to_size = irc_parms['crop_to_size']
            self.tb_contents = self.map_parameters("IRC_OUTPUT", crop_to_size, self.tb_contents)
            self.tb_contents = self.map_parameters("CROP_X", width_start_idx, self.tb_contents)
            self.tb_contents = self.map_parameters("CROP_Y", height_start_idx, self.tb_contents)

            ###################################
        # OSD
        osd_parms = self.ref_config["on_screen_display"]
        if "on_screen_display" in dut:
            self.tb_contents = self.map_parameters("X_OFFSET", osd_parms['x_offset'], self.tb_contents)
            self.tb_contents = self.map_parameters("Y_OFFSET", osd_parms['y_offset'], self.tb_contents)
            self.tb_contents = self.map_parameters("OSD_WIDTH", osd_parms['width'], self.tb_contents)
            self.tb_contents = self.map_parameters("OSD_HEIGHT", osd_parms['height'], self.tb_contents)
            self.tb_contents = self.map_parameters("ALPHA", osd_parms['alpha'], self.tb_contents)

            # update fg_color and bg_color
            # convert each value to a hex value and concatenate the hex values
            fg_values = self.get_osd_params(osd_parms["fg_color"]) 
            bg_values = self.get_osd_params(osd_parms["bg_color"])
            
            self.tb_contents = self.map_parameters("OSD_COLOR_FG", f"24'h{fg_values}", self.tb_contents)
            self.tb_contents = self.map_parameters("OSD_COLOR_BG", f"24'h{bg_values}", self.tb_contents)

            ###################################
        # Scale
        scale_parms = self.ref_config["scale"]
        if "scale" in dut:
            
            self.tb_contents = self.map_parameters("S_OUT_CROP_H", scale_parms['new_height'], self.tb_contents)
            self.tb_contents = self.map_parameters("S_OUT_CROP_W", scale_parms['new_width'], self.tb_contents)
            
            scale_fact_h, scale_fact_w, crop_in_h, crop_in_w = self.get_scale_params(
                self.rm_log_file
            )
            
            self.tb_contents = self.map_parameters("SCALE_W", scale_fact_w, self.tb_contents)
            self.tb_contents = self.map_parameters("SCALE_H", scale_fact_h, self.tb_contents)
            self.tb_contents = self.map_parameters("S_IN_CROP_W", crop_in_w, self.tb_contents)
            self.tb_contents = self.map_parameters("S_IN_CROP_H", crop_in_h, self.tb_contents)

                ###################################
        # YUV_Conversion
        yuv_parms = self.ref_config["yuv_conversion_format"]
        if "yuv_conversion_format" in dut:
            conv_format = yuv_parms["conv_type"]
            if conv_format == "422" and "RGB Conversion = False" in self.rm_log_file:
                self.tb_contents = self.map_parameters("YUV444TO422_Value", 1, self.tb_contents)

            else:
                self.tb_contents = self.map_parameters("YUV444TO422_Value", 0, self.tb_contents)


        # write file
        with open(self.tb_path, "w", encoding="utf-8") as file:
            file.write(self.tb_contents)

        self.save_testbench()

    def execute(self):
        """Update the testbench file w.r.t tb_select tag"""

        # Load refernece config, testbench and RM logs
        self.load_rm_logs()
        self.load_testbench()
        self.load_ref_config() 

        # For video processing
        if self.tb_select == 2:
            self.update_testbench(self.ref_config["platform"]["dut"])
            self.update_vip_testbench(self.ref_config["platform"]["dut"])

        # For single frame processing 
        else:
            if self.tb_select == 0:
                self.update_testbench(self.ref_config["platform"]["dut"])
            else:
                self.update_vip_testbench(self.ref_config["platform"]["dut"])




                  