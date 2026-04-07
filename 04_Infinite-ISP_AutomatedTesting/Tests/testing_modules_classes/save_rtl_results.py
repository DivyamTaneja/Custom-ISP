"""
description
"""

from pathlib import Path
import subprocess
import re
import shutil
from testing_modules_classes.config_manager import ConfigManager
from testing_modules_classes.testbench_manager import TestbenchManager

class SaveRTLResults:
    def __init__(self, rtl_repo_path, rm_results_path, remove_rows, remove_border, tb_select, vivado_path = None):
        self.rm_results_path = Path(rm_results_path)
        self.rtl_repo_path = Path(rtl_repo_path)
        self.remove_rows = remove_rows
        self.remove_border = remove_border
        self.tb_select = tb_select
        self.vivado_path = vivado_path
            
    def get_vivado_path(self):
        try:
            which_output = subprocess.check_output(["which", "vivado"])
            self.vivado_path = which_output.decode("utf-8").strip()
        except subprocess.CalledProcessError:
            print("Vivado not found. Please specify the path manually.")
            exit(1)

    def get_RTL_stats(self):
        """Read RTL ststs from binary file generated in xsim folder"""
        self.xsim_path = self.rtl_repo_path/"fpga/vivado/isp_rtl/isp_rtl.sim/sim_1/behav/xsim"        
        rtl_stats_path = self.rm_results_path /"RTL_stats"
        
        stats_file_tags = ["AE", "DGAIN", "rgain", "bgain"]

        for file in self.xsim_path.iterdir():
            if file.name.split("_")[0] in stats_file_tags:
                
                if not rtl_stats_path.exists():
                    rtl_stats_path.mkdir(parents=True, exist_ok=False)

                shutil.copy(file, rtl_stats_path/file.name)

    def run_simulation(self):
        """
        Run simulation using the tcl automation script
        """
        # create folder to save Rl results
        (self.rm_results_path/"RTL_out").mkdir(parents=True, exist_ok=True)

        # run tcl file to generate RTL results
        self.tcl_script_path = self.rtl_repo_path/"fpga/vivado/isp_rtl/tb_automation_script_cyclic.tcl"
        subprocess.run([self.vivado_path, "-mode", "tcl", "-source", self.tcl_script_path], check=True)
    
    def copy_data(self, filename_tag):
        """Copy bin files for each image in a separate folder to run 
        simulation on a given configuration"""
        new_dir = self.rm_results_path/"temp"
        
        if new_dir.exists():
            shutil.rmtree(new_dir)
        new_dir.mkdir(parents =True, exist_ok=False)

        # copy all files with the given filename_tag
        input_dir = self.rm_results_path/"input"
        for filepath in input_dir.iterdir():
            if filename_tag in filepath.name and filepath.suffix==".bin": 
                print(f"Copying file {filename_tag} in temp")
                shutil.copy2(filepath, new_dir/filepath.name)

                # rename files by appending "_0" in filename (requirement of seq testbench)
                self.append_str_in_filename(new_dir/filepath.name,"_0")

    def process_single_frame(self):
        """Run simulation on each frame individually."""
        raw_files = [file.name for file in self.config_manager.dataset_path.iterdir() if file.suffix == ".raw"]
        
        for raw in raw_files:
            raw_without_ext = Path(raw).stem
            config_path =  [file for file in (self.rm_results_path/"config").iterdir() if re.match(rf".*{re.escape(raw_without_ext)}.*\.yaml", file.name)]
            assert len(config_path)==1, "Config file not found!"
            
            # update testbech
            self.tb_manager = TestbenchManager(self.rtl_repo_path, self.tb_select, config_path[0], True, self.rm_results_path)
            self.tb_manager.execute()
            
            # update tcl script once
            self.tcl_manager = Tcl_script_manager(self.rtl_repo_path, self.tb_select, config_path[0], self.rm_results_path)
            self.tcl_manager.execute()
            
            # move image data in a separate directory
            self.copy_data(raw_without_ext)

            # run simulation
            self.run_simulation()
        
        self.restore_filenames(self.rm_results_path/"RTL_out")
        # self.restore_state()
              
    def video_processing(self):
        """Run simulation with sequential testbench and compare stats."""
        tb_sel = 2
        config_path = [file for file in  (self.rm_results_path/"config").iterdir() if re.match(r".*_0_.*\.yaml", file.name)]
        # config_path = self.config_manager.config_path
        
        # update testbech
        self.tb_manager = TestbenchManager(self.rtl_repo_path, tb_sel, config_path[0], True, self.rm_results_path)
        self.tb_manager.execute()
        
        # update tcl script
        self.tcl_manager = Tcl_script_manager(self.rtl_repo_path, tb_sel, config_path[0], self.rm_results_path)
        self.tcl_manager.execute()

        # run simulation
        self.run_simulation()

    def restore_state(self):
        """Delete the temporary directories to restore directory state"""
        shutil.rmtree(self.rm_results_path / "RTL_in")

    def append_str_in_filename(self, file_path, str):
        """This function appends the given str at the end of the
        given filename."""

        # Split the filename and extension
        name, extension = file_path.stem, file_path.suffix

        # Append str to the end of the filename
        new_filename = name + str + extension

        # Rename the file
        if new_filename!=file_path.name:
            (file_path).replace(file_path.parent/new_filename)
    
    def restore_filenames(self, dir_path):
        """Once the dataset processing is completed, remove the appended str in filename
        to restore the original filenames of the input data."""

        dir_path = Path(dir_path)
        filenames = [file for file in dir_path.iterdir() if file.suffix == ".bin"]

        for f_name in filenames:

            # Split the filename and extension
            name, extension = f_name.stem, f_name.suffix
            
            new_filename = "_".join(name.split("_")[0:-1])  + extension
            (f_name).replace(f_name.parent/new_filename)
    
    def execute(self): 
        """
        Generate RTL results 
        """
        # Get vivado path
        self.get_vivado_path()

        # create class instance to load tv_config
        self.config_manager = ConfigManager(self.rm_results_path/"tv_config.yml")
        self.config_manager.load_tv_config()

        # video processing
        if self.config_manager.video_mode:
            self.video_processing()
            self.get_RTL_stats()
        else:
            self.process_single_frame()
            

class Tcl_script_manager:
    def __init__(self, rtl_repo_path, tb_select_tag, ref_config_path, rm_res_path):
        self.rtl_repo_path = rtl_repo_path
        self.tb_select = tb_select_tag
        self.ref_config_path = ref_config_path
        self.tcl_script_path = self.rtl_repo_path/"fpga/vivado/isp_rtl/tb_automation_script_cyclic.tcl"
        self.use_py_script = 1
        self.rm_res_path = rm_res_path

    def load_ref_config(self):
        """Load the reference configuration file using ConfigManager"""
        self.ref_config_manager = ConfigManager(self.rm_res_path/"tv_config.yml")
        self.ref_config_manager.load_tv_config()
        self.ref_config_manager.load_infisp_config(self.ref_config_path)
        self.ref_config = self.ref_config_manager.img_config
        self.tv_config = self.ref_config_manager.automation_config
    
    def update_tclscript(self):
    
        """This function updates the path and given flags in tcl script using regex."""
        
        with open(self.tcl_script_path, "r", encoding="utf-8") as file:
            contents = file.read()

        # extract image dimension from sensor info
        height = self.ref_config["sensor_info"]["height"]
        width = self.ref_config["sensor_info"]["width"]

        # set RTL and RM repo path
        contents = re.sub(r"set rtl_repo_path .*", f"set rtl_repo_path \"{self.rtl_repo_path}\"", contents)
        # set flags    
        contents = re.sub(r"set rgb_inp_en\s+\d+", f"set rgb_inp_en {self.rgb_input_en}", contents, count=1)
        contents = re.sub(r"set use_py_script\s+\d+", f"set use_py_script {self.use_py_script}", contents)
        contents = re.sub(r"set tb_select\s+\d+", f"set tb_select {self.tb_select}", contents)
        contents = re.sub(r"set Frames\s+\d+", f"set Frames {self.frames}", contents)
        contents = re.sub(r"set cyclic\s+\d+", f"set cyclic 1", contents)

        # set paths for input and output files
        in_dir_name = "input" if self.ref_config_manager.video_mode else "temp"
        contents = re.sub(r"set sourceFolder\s+.*", "set sourceFolder  \""+f"{self.rtl_repo_path.parent}/{self.rm_res_path}/{in_dir_name}\"", contents, count=1)
        contents = re.sub(r"set sourceFolder_rgb\s+.*", "set sourceFolder_rgb  \""+f"{self.rtl_repo_path.parent}/{self.rm_res_path}/{in_dir_name}\"", contents, count=1)
        contents = re.sub(r"set move_to_path\s+.*", "set move_to_path  \""+f"{self.rtl_repo_path.parent}/{self.rm_res_path}/RTL_out\"", contents, count=1)

        # update height and width
        contents = re.sub(r"set  V_DISP\s+\d+", f"set  V_DISP  {height}", contents)
        contents = re.sub(r"set  H_DISP\s+\d+", f"set  H_DISP  {width}", contents)

        # write the updated file
        with open(self.tcl_script_path, "w", encoding="utf-8") as file:
            file.write(contents)

    def get_flags_for_tcl_automation(self):
    
        """This function sets the flags in tcl_automation script w.r.t device under test dut."""

        dut, n_frames = self.ref_config["platform"]["dut"], self.ref_config["platform"]["total_frames"]

        # get list of modules from config
        module_lst = list(self.ref_config.keys())[2:]

        # modules with single channel input crop-->demosaic
        modules_ch1 = module_lst[0: module_lst.index("demosaic")+1]
        
        # modules with 3 -channel input
        modules_ch3 = module_lst[module_lst.index("demosaic")+1: module_lst.index("2d_noise_reduction")+1] 
        
        # rgb_input_en is defined w.r.t to channels in the input array for RTL
        if dut[0] in modules_ch1:
            self.rgb_input_en = 0
        elif dut[0] in modules_ch3:    
            self.rgb_input_en = 1
        else:
            self.rgb_input_en = 1

        # set number of frames to run sequential simulation
        if self.ref_config_manager.video_mode:
            self.frames = n_frames
            
        else:
            self.frames = 1

    def execute(self):
        """update tcl automation script"""
        print("Updating TCL automation script...")
        self.load_ref_config()
        self.get_flags_for_tcl_automation()    
        self.update_tclscript()