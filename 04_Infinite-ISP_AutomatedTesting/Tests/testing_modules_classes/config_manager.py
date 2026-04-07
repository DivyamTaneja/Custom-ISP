"""
File: save_config.py
Description: Class to save and update the config file
Author: 10xEngineers Pvt Ltd
------------------------------------------------------------
"""
from datetime import datetime
from pathlib import Path
import yaml
import pandas as pd

# utilities to save the config_automate exactly as config.yml
class CustomDumper(yaml.Dumper):

    """This class is a custom YAML dumper that overrides the default behavior
    of the increase_indent and write_line_break methods. It ensures that indentations
    and line breaks are inserted correctly in the output YAML file."""

    def increase_indent(self, flow=False, indentless=False):
        """For indentation"""
        return super(CustomDumper, self).increase_indent(flow, False)

    def write_line_break(self, data=None):
        """For line break"""
        super().write_line_break(data)
        if len(self.indents) == 1:
            self.stream.write("\n")


class ConfigManager:
    """Class to update and dump config files (nested_dictionaries) with customized settings"""

    def __init__(self, tv_config):

        if isinstance(tv_config, str) or isinstance(tv_config, Path):
            self.automation_config = self.read_config(tv_config)
        else:
            self.automation_config = tv_config
        
        self.input_config = self.automation_config.copy()

    def load_infisp_config(self, config):
        """Load config file at the given path to run InfiniteISP pipeline on an image."""
        if isinstance(config, str) or isinstance(config, Path):
            self.img_config = self.read_config(config)
        else:
            self.img_config = config

    def read_config(self, path):
        """Read the config file at the given path"""
        with open(Path(path), "r", encoding="utf-8") as file:
            return yaml.safe_load(file)

    def load_tv_config(self):
        """Read parameters from tv_config dictionary."""

        self.dataset_path = Path(self.automation_config["dataset_path"])
        self.config_path = Path(self.automation_config["config_path"])
        self.video_mode = self.automation_config["video_mode"]
        self.dut = self.automation_config["dut"]
        self.save_all_dut_out = self.automation_config["save_all_dut_output"]

        # Read the status of each module from the config file
        self.crop = self.automation_config["crop"]
        self.dpc = self.automation_config["dead_pixel_correction"]
        self.blc = self.automation_config["black_level_correction"]
        self.oecf = self.automation_config["oecf"]
        self.dgain = self.automation_config["digital_gain"]
        self.bnr = self.automation_config["bayer_noise_reduction"]
        self.awb = self.automation_config["auto_white_balance"]
        self.wbal = self.automation_config["white_balance"]
        self.dem = self.automation_config["demosaic"]
        self.ccm = self.automation_config["color_correction_matrix"]
        self.gamma = self.automation_config["gamma_correction"]
        self.aex = self.automation_config["auto_exposure"]
        self.csc = self.automation_config["color_space_conversion"]
        self.sha = self.automation_config["sharpen"]
        self.nr2d = self.automation_config["2d_noise_reduction"]
        self.rgb_conv = self.automation_config["rgb_conversion"]
        self.irc = self.automation_config["invalid_region_crop"]
        self.osd = self.automation_config["on_screen_display"]
        self.scale = self.automation_config["scale"]
        self.yuv = self.automation_config["yuv_conversion_format"]

        self.new_params = [
            self.crop,
            self.dpc,
            self.blc,
            self.oecf,
            self.dgain,
            self.bnr,
            self.awb,
            self.wbal,
            self.dem,
            self.ccm,
            self.gamma,
            self.aex,
            self.csc,
            self.sha,
            self.nr2d,
            self.rgb_conv,
            self.irc,
            self.osd,
            self.scale,
            self.yuv,
        ]

    def get_save_path(self):
        """Results are saved in a new directory at ./test_vectors."""
        return Path(f"./test_vectors/{self.out_folder_name()}")

    def enable_3a(self):
        """Update is_enable flag for 3A modules"""
        print("Enabling 3A modules")
        self.wbal["is_enable"] = True
        self.awb["is_enable"] = True
        self.aex["is_enable"] = True
        self.video_mode = True

    def get_module_info(self):
        """Extarct module information from DUT list and config."""

        # get module names from config
        self.default_modules = ["digital_gain", "demosaic", "color_space_conversion"]
        self.module_tags = list(self.img_config.keys())[2:]

        # get the name of input module for RTL simulation
        self.first_mod_in_dut = self.dut[0]
        self.last_mod_in_dut = self.dut[-1]
        input_module_idx = self.module_tags.index(self.first_mod_in_dut) - 1
        self.input_module = self.module_tags[input_module_idx]

    def out_folder_name(self):

        """Define the output directory with datetime stamp."""

        dut_names = (
            self.dut[0] if len(self.dut) == 1 else self.dut[0] + "_to_" + self.dut[-1]
        )
        self.folder_name = datetime.now().strftime("%Y%m%d_%H%M%S") + "-" + dut_names
        return self.folder_name

    def restore_config(self, tv_config_path):
        """Restore the input config after the execution of the automation scripts."""

        # Set list format to flowstyle to dump yaml file
        yaml.add_representer(list, self.represent_list)

        # Dump input config
        with open(tv_config_path, "w", encoding="utf-8") as file:
            yaml.dump(
                self.input_config,
                file,
                sort_keys=False,
                Dumper=CustomDumper,
                width=17000,
            )

    def represent_list(self, class_obj, data):
        """This function ensures that the lookup table are stored on flow style
        to keep the saved yaml file readable."""
        return class_obj.represent_sequence(
            "tag:yaml.org,2002:seq", data, flow_style=True
        )

    def save_config(self, save_path, save_tv_config=False):
        """This function saves a dictionary as a yaml file using custom dumper."""
        # create directory if needed
        save_path.parent.mkdir(parents=True, exist_ok=True)
        # Set list format to flowstyle to dump yaml file
        yaml.add_representer(list, self.represent_list)

        if save_tv_config:
            save_config = self.automation_config
        else:
            save_config = self.img_config

        with open(save_path, "w", encoding="utf-8") as file:
            yaml.dump(
                save_config,
                file,
                sort_keys=False,
                Dumper=CustomDumper,
                width=17000,
            )

    def update_config(self, config_file, module, keys, values, is_save):
        """This function updates a scecific dictionary (module) in a
        nested dictionary(config file)."""
        for key, value in zip(keys, values):
            if keys and config_file[module][key] != value:
                config_file[module][key] = value

        # enable is_debug flag
        config_file[module]["is_debug"] = True

        if is_save:
            config_file[module]["is_save"] = True
        else:
            config_file[module]["is_save"] = False

    def set_platform(self, raw_filename):

        """Hard code variables under platform to ensure smooth execution."""

        # update save_lut flag in config
        self.img_config["platform"]["save_lut"] = True

        # disable render_3a flag if video_mode is enabled
        if self.video_mode:
            self.img_config["platform"]["render_3a"] = False

        # It is mandatory to save test vectors as numpy arrays
        if self.img_config["platform"]["save_format"] == "png":
            self.img_config["platform"]["save_format"] = "both"

        # update filename in config
        self.img_config["platform"]["filename"] = raw_filename

        # add a key for number of frames
        self.count_frames()
        self.img_config["platform"]["total_frames"] = self.total_frames
        
        # add a key for dut
        self.img_config["platform"]["dut"] = self.dut

        # update rgb_out flag in platform
        self.img_config["platform"]["rgb_output"] = self.img_config["rgb_conversion"]["is_enable"]
    
    def should_save(self, module, next_module):

        """Checks if the current module output should be saved or not
        depending on save_all_dut_out flag."""

        if (module in self.dut and module == "crop") or (
            next_module == "yuv_conversion_format"
            and "yuv_conversion_format" in self.dut
        ):
            return True
        else:
            if self.save_all_dut_out:
                return module in self.dut or next_module in self.dut
            else:
                return (
                    module == self.last_mod_in_dut
                    or next_module == self.first_mod_in_dut
                )

    def update_config_wrt_tvconfig(self):

        """Update the is_enable and is_save flag in config file w.r.t tv_config.
        If save_all_dut_out is enabled, output of each module in dut list is saved.
        Otherwise the output of the first and last module is saved."""

        # get module names from config
        self.get_module_info()

        for idx, module in enumerate(self.module_tags):
            # update is_save flag
            try:
                next_module = self.module_tags[idx + 1]

                if module in self.default_modules:
                    # For default modules, update is_save from tv_config
                    is_save = self.new_params[idx]["is_save"]
                else:
                    is_save = self.should_save(module, next_module)

            except IndexError:
                if self.save_all_dut_out or idx==len(self.module_tags)-1:
                    is_save = True if module in self.dut else False
                else:
                    is_save = False

            # update is_enable flag for modules in dut
            if module in self.dut and module not in self.default_modules:
                self.new_params[idx]["is_enable"] = True

            self.update_config(
                self.img_config,
                module,
                self.new_params[idx].keys(),
                self.new_params[idx].values(),
                is_save,
            )

    def update_datapath(self, save_path, dir_name):
        """This function updates the datapath in tv_config file."""

        save_path = Path(save_path)

        # update datapath
        parent_dir = Path(self.automation_config["dataset_path"]).parent.parent
        raw_folder_name = Path(self.automation_config["dataset_path"]).name
        self.automation_config["dataset_path"] = "./" + str(
            parent_dir / dir_name / raw_folder_name
        )

        # save config file
        self.save_config(save_path, save_tv_config=True)

    def update_config_for_scene(self, save_path, fpga_stats_path):
        """Update the AWB gains and DG index in config file automatically
        when processing a new scene."""

        save_path = Path(save_path)

        # Read stats
        fpga_stats_df = pd.read_csv(fpga_stats_path, delimiter=r"\s+")

        # Extract WB gains and DG
        wb_rgain = fpga_stats_df["WB_RGain"][0]
        wb_bgain = fpga_stats_df["WB_BGain"][0]
        digital_gain = fpga_stats_df["DG_Gain"][0]

        # convert hex values to decimal (float), for 8 bit precesion: divide by 2^8
        wb_rgain = int(wb_rgain, 16) / 256
        wb_bgain = int(wb_bgain, 16) / 256

        self.load_infisp_config(self.config_path)

        # Update values
        dg_index = self.img_config["digital_gain"]["gain_array"].index(digital_gain)

        self.img_config["white_balance"]["r_gain"] = wb_rgain
        self.img_config["white_balance"]["b_gain"] = wb_bgain
        self.img_config["digital_gain"]["current_gain"] = dg_index

        # Save config
        self.save_config(save_path)

    def count_frames(self):
        """Count the number of frames for video processing"""
        if self.video_mode:
            self.total_frames = len(list(self.dataset_path.glob("*.raw")))

        else:
            self.total_frames = 1