# set paths of the infinite-isp repo (inf_isp_path) and rtl project path (rtl_path) in this file   
cd ../../../../
set path [pwd]

set rtl_repo_path "$path/Infinite-ISP_RTL"

# set rgb_inp_en to 1 if input to RTL is 3 channel otherwise 0
set rgb_inp_en 0

# set path to input files
set sourceFolder "$path/Infinite-ISP_RTL/tv/input"

# for 3 channel inputs
set sourceFolder_rgb  "$path/Infinite-ISP_RTL/tv/input"

# set path to output directory
set move_to_path  "$path/Infinite-ISP_RTL/tv/output"

# set this flag to 0 when using this script in vivado
set use_py_script 0

# select testbench: 
# 0 for tb_isp_top, 1 tb_vip_top and 2 for sequential top
set tb_select 2

# Number of Frames for which simulation will be run
# Required input frames in .bin format
set Frames 1
set cyclic 1

##########################################################################
set inf_isp_path "${rtl_repo_path}/sim/py_scripts/infinite_isp_GM"
set rtl_path "${rtl_repo_path}/fpga/vivado/isp_rtl" 

set tb_path "${rtl_path}/isp_rtl.srcs/sim_1/new" 

set destinationFolder "${rtl_path}/isp_rtl.sim/sim_1/behav/xsim"

# Open Vivado from tcl shell
if { [get_projects] != "" } {
    puts "The project is already open"
} else {
    start_gui
	open_project "${rtl_path}/isp_rtl.xpr"
	update_compile_order -fileset sources_1
}

set_property top tb_isp_top [get_filesets sim_1]
set_property top_lib xil_defaultlib [get_filesets sim_1]
update_compile_order -fileset sim_1
set filename "tb_isp_top.v"

if {$tb_select == 0} {
    set_property top tb_isp_top [get_filesets sim_1]
	set_property top_lib xil_defaultlib [get_filesets sim_1]
	update_compile_order -fileset sim_1
	set filename "tb_isp_top.v"
} elseif {$tb_select == 1} {
	set_property top tb_vip_top [get_filesets sim_1]
	set_property top_lib xil_defaultlib [get_filesets sim_1]
	update_compile_order -fileset sim_1
	set filename "tb_vip_top.v"
	set rgb_inp_en 0
    
} elseif {$tb_select == 2} {
	set_property top tb_seq_top [get_filesets sim_1]
	set_property top_lib xil_defaultlib [get_filesets sim_1]
	update_compile_order -fileset sim_1
	set filename "tb_seq_simulation.sv"
    
} else {
    # Any other test bench will be placed here
}

set USE_CROP 1
set USE_DPC 1
set USE_BLC 1
set USE_OECF 1
set USE_DGAIN 1
set USE_LSC 1
set USE_BNR 1
set USE_WB 1
set USE_DEMOSIC 1
set USE_CCM 	1
set USE_GAMMA 	1
set USE_CSC 	1
set USE_LDCI 	0
set USE_2DNR 	0
set USE_EE 		0
set USE_AWB 1
set USE_AE 1


# clock period in ns
set CLK 20

# parameters for display
set  H_FRONT 5
set  H_PULSE 10
set  H_BACK  2
# width
set  H_DISP  2592
set  V_FRONT 6
set  V_PULSE 20
set  V_BACK  3
# height
set  V_DISP  1536
set  H_POL   0
set  V_POL   1

# Reset delay in ns
set reset_delay		30

# Simulation constant in ns
set sim_constant 	1000

# Module delays in clock cycles
set Prop_delay		2
set DPC_delay		11
set BLC_delay		5
set OECF_delay		3
set DGAIN_delay		3
set LSC_delay		0
set BNR_delay		57
set WB_delay		4
set DEMOSIC_delay	10
set CCM_delay		5
set GAMMA_delay		3
set CSC_delay		10
set LDCI_delay		0
set NR2D_delay		35
set EE_delay		0
set AE_delay		0
set AWB_delay		0

# VSYNC Const
set VSYNC_CONST		[expr ( ($CLK * ($H_FRONT + $H_PULSE + $H_BACK + $H_DISP) * ($V_FRONT + $V_PULSE)) + ($CLK * ($H_FRONT + $H_PULSE + $H_BACK + $H_DISP)) )]

# Cumulative modular delay in ns
set modules_delay	[expr ($CLK * ($Prop_delay + $USE_DPC*$DPC_delay + $USE_BLC*$BLC_delay + $USE_OECF*$OECF_delay + $USE_DGAIN*$DGAIN_delay + $USE_LSC*$LSC_delay + $USE_BNR*$BNR_delay + $USE_WB*$WB_delay + $USE_DEMOSIC*$DEMOSIC_delay + $USE_CCM*$CCM_delay + $USE_GAMMA*$GAMMA_delay + $USE_CSC*$CSC_delay + $USE_LDCI*$LDCI_delay + $USE_2DNR*$NR2D_delay + $USE_EE*$EE_delay + $USE_AE*$AE_delay + $USE_AWB*$AWB_delay))]

# computing the requird simulation time
set simulation_time [expr (($CLK * (($H_FRONT + $H_PULSE + $H_BACK + $H_DISP) * ($V_FRONT + $V_PULSE + $V_BACK + $V_DISP))) + ($CLK * ($H_FRONT + $H_PULSE + $H_BACK + $H_DISP) * ($V_FRONT + $V_PULSE)) + ($CLK * ($H_FRONT + $H_PULSE + $H_BACK + $H_DISP)) + $reset_delay + $modules_delay - $sim_constant) ]
set simulation_time_cyclic [expr ( ($Frames * (($CLK * (($H_FRONT + $H_PULSE + $H_BACK + $H_DISP) * ($V_FRONT + $V_PULSE + $V_BACK + $V_DISP))) + $modules_delay)) + $VSYNC_CONST + $reset_delay - $sim_constant) ]
#puts $simulation_time

if {$cyclic == 1} {
if {$rgb_inp_en == 0} {
puts "inside if"
# Go to infinite ISP directory and copy the files into RTL xsim directory 
set fileExtension ".bin"
set inputImageName [glob $sourceFolder *$fileExtension]
set fileList [glob -directory $sourceFolder *$fileExtension]
set numFilesCopied [llength $fileList] 
puts "Number of files copied: $numFilesCopied"
foreach file $fileList {
    file copy -force $file [file join $destinationFolder [file tail $file]]
}

# Get the names of the input files again from the folder of infinite isp 
cd $sourceFolder
set inputImageName [glob *.bin]
# Following loop will be used to change the test bench file and run the simulation 
cd $tb_path
 
set fileContents [read [open $filename r]]
set firstFileName [lindex $inputImageName 0]
  # Removing extension
set firstFileName [string range $firstFileName 0 [expr {[string length $firstFileName] - 6 - 1}]]
#puts "file name: $firstFileName"
#set file1 "${firstFileName}bin"
#puts "file1 name: $file1"
  
  # setting up IN_FILE parameter
regsub -all {localparam IN_FILE\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE = \"$firstFileName\"" fileContents
  # The following 
regsub -all {localparam IN_FILE_G\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_G = \"$firstFileName\"" fileContents
regsub -all {localparam IN_FILE_R\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_R = \"$firstFileName\"" fileContents
regsub -all {localparam IN_FILE_B\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_B = \"$firstFileName\"" fileContents
  
  # ensuring that rgb_inp_en = 0  
regsub -all {rgb_inp_en\s*=\s*1} $fileContents {rgb_inp_en = 0} fileContents
   
  # Adding RTL_ to the begining of input file
set file "RTL_${firstFileName}"
set rgain_file "rgain_${firstFileName}.bin"
set bgain_file "bgain_${firstFileName}.bin"
   
  
  # setting up OUT_FILE  parameter 
regsub -all {localparam OUT_FILE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE = \"$file\"" fileContents
regsub -all {localparam OUT_FILE_rgain\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_rgain = \"$rgain_file\"" fileContents
regsub -all {localparam OUT_FILE_bgain\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_bgain = \"$bgain_file\"" fileContents


  # For dumping AE Response
set AE_RESPONSE "AE_RESPONSE_${file}.bin"
regsub -all {localparam OUT_FILE_AE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE = \"$AE_RESPONSE\"" fileContents
set AE_SKEWNESS "AE_SKEWNESS_${file}.bin"
regsub -all {localparam OUT_FILE_AE_SKEWNESS\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE_SKEWNESS= \"$AE_SKEWNESS\"" fileContents
set DG_INDEX "DGAIN_INDEX_${file}.bin"
regsub -all {localparam OUT_FILE_DG\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_DG= \"$DG_INDEX\"" fileContents

  # writing the new file after all modifications
set outfile [open $filename w]
puts -nonewline $outfile $fileContents
close $outfile


  
cd $destinationFolder
launch_simulation
run $simulation_time_cyclic ns
close_sim
	} else {
    cd $sourceFolder_rgb
	set fileExtension ".bin"
	set inputImageName [glob $sourceFolder_rgb R_*$fileExtension]
	set fileList [glob -directory $sourceFolder_rgb R_*$fileExtension]
	foreach file $fileList {
		#file copy -force $file [file join $destinationFolder [file tail $file]]
		set file_tail [file tail $file]
		set tail_gb [string range $file_tail 1 end]
		set tail_r $file_tail
		set tail_g "G${tail_gb}"
		set tail_b "B${tail_gb}"
		set size_file [string length $file]
		set size_tail [string length $file_tail]
		set diff [expr $size_file - $size_tail]
		set file_head [string range $file 0 [expr $diff -1 ]]
		
		set file_r $file
		set file_g "${file_head}${tail_g}"
		set file_b "${file_head}${tail_b}"
		
		file copy -force $file_r [file join $destinationFolder [file tail $file_r]]
		file copy -force $file_g [file join $destinationFolder [file tail $file_g]]
		file copy -force $file_b [file join $destinationFolder [file tail $file_b]]
	}
	cd $tb_path
		
	set tail_r [string range $tail_r 0 [expr {[string length $tail_r] - 6 - 1}]]
	set tail_g [string range $tail_g 0 [expr {[string length $tail_g] - 6 - 1}]]
	set tail_b [string range $tail_b 0 [expr {[string length $tail_b] - 6 - 1}]]
	set fileContents [read [open $filename r]]
	regsub -all {rgb_inp_en\s*=\s*0} $fileContents {rgb_inp_en = 1} fileContents
	regsub -all {localparam IN_FILE\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE = \"$tail_r\"" fileContents 
	regsub -all {localparam IN_FILE_R\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_R = \"$tail_r\"" fileContents
	regsub -all {localparam IN_FILE_G\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_G = \"$tail_g\"" fileContents
	regsub -all {localparam IN_FILE_B\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_B = \"$tail_b\"" fileContents
		
	set out_file [string range $tail_r 2 end]
	set out_file "RTL_${out_file}"
	regsub -all {localparam OUT_FILE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE = \"$out_file\"" fileContents
		
	# For dumping AE Response
	set AE_RESPONSE "AE_RESPONSE_${out_file}.bin"
	regsub -all {localparam OUT_FILE_AE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE = \"$AE_RESPONSE\"" fileContents
	set AE_SKEWNESS "AE_SKEWNESS_${out_file}.bin"
 	regsub -all {localparam OUT_FILE_AE_SKEWNESS\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE_SKEWNESS= \"$AE_SKEWNESS\"" fileContents
	# For Dumping DGain Index 
	set DG_INDEX "DGAIN_INDEX_${out_file}.bin"
	regsub -all {localparam OUT_FILE_DG\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_DG = \"$DG_INDEX\"" fileContents
		
	set outfile [open $filename w]
	puts -nonewline $outfile $fileContents
	close $outfile
		
	cd $destinationFolder
	launch_simulation
	run $simulation_time_cyclic ns
	close_sim
		
		
	}
	} else {
if {$rgb_inp_en == 0} {
puts "inside if"
# Go to infinite ISP directory and copy the files into RTL xsim directory 
set fileExtension ".bin"
set inputImageName [glob $sourceFolder *$fileExtension]
set fileList [glob -directory $sourceFolder *$fileExtension]
foreach file $fileList {
    file copy -force $file [file join $destinationFolder [file tail $file]]
}

# Get the names of the input files again from the folder of infinite isp 
cd $sourceFolder
set inputImageName [glob *.bin]
# Following loop will be used to change the test bench file and run the simulation 
foreach file $inputImageName {
  cd $tb_path
 
  set fileContents [read [open $filename r]]
  
  # setting up IN_FILE parameter
  regsub -all {localparam IN_FILE\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE = \"$file\"" fileContents
  # The following 
  regsub -all {localparam IN_FILE_G\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_G = \"$file\"" fileContents
  regsub -all {localparam IN_FILE_R\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_R = \"$file\"" fileContents
  regsub -all {localparam IN_FILE_B\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_B = \"$file\"" fileContents
  
  # ensuring that rgb_inp_en = 0  
  regsub -all {rgb_inp_en\s*=\s*1} $fileContents {rgb_inp_en = 0} fileContents
   
  # Adding RTL_ to the begining of input file
  set file "RTL_${file}"
  set rgain_file "rgain_${file}"
  set bgain_file "bgain_${file}"
   
  
  # setting up OUT_FILE  parameter 
  regsub -all {localparam OUT_FILE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE = \"$file\"" fileContents
  regsub -all {localparam OUT_FILE_rgain\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_rgain = \"$rgain_file\"" fileContents
  regsub -all {localparam OUT_FILE_bgain\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_bgain = \"$bgain_file\"" fileContents


  # For dumping AE Response
  set AE_RESPONSE "AE_RESPONSE_${file}"
  regsub -all {localparam OUT_FILE_AE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE = \"$AE_RESPONSE\"" fileContents
  set AE_SKEWNESS "AE_SKEWNESS_${file}"
  regsub -all {localparam OUT_FILE_AE_SKEWNESS\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE_SKEWNESS= \"$AE_SKEWNESS\"" fileContents


  # writing the new file after all modifications
  set outfile [open $filename w]
  puts -nonewline $outfile $fileContents
  close $outfile


  
  cd $destinationFolder
  launch_simulation
  run $simulation_time ns
  close_sim
  
	}
	} else {
    cd $sourceFolder_rgb
	set fileExtension ".bin"
	set inputImageName [glob $sourceFolder_rgb R_*$fileExtension]
	set fileList [glob -directory $sourceFolder_rgb R_*$fileExtension]
	foreach file $fileList {
		#file copy -force $file [file join $destinationFolder [file tail $file]]
		set file_tail [file tail $file]
		set tail_gb [string range $file_tail 1 end]
		set tail_r $file_tail
		set tail_g "G${tail_gb}"
		set tail_b "B${tail_gb}"
		set size_file [string length $file]
		set size_tail [string length $file_tail]
		set diff [expr $size_file - $size_tail]
		set file_head [string range $file 0 [expr $diff -1 ]]
		
		set file_r $file
		set file_g "${file_head}${tail_g}"
		set file_b "${file_head}${tail_b}"
		#puts $file_r
		#puts $file_g
		#puts $file_b
		
		file copy -force $file_r [file join $destinationFolder [file tail $file_r]]
		file copy -force $file_g [file join $destinationFolder [file tail $file_g]]
		file copy -force $file_b [file join $destinationFolder [file tail $file_b]]
		
		cd $tb_path
		
		set fileContents [read [open $filename r]]
		regsub -all {rgb_inp_en\s*=\s*0} $fileContents {rgb_inp_en = 1} fileContents
		regsub -all {localparam IN_FILE\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE = \"$tail_r\"" fileContents 
		regsub -all {localparam IN_FILE_R\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_R = \"$tail_r\"" fileContents
		regsub -all {localparam IN_FILE_G\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_G = \"$tail_g\"" fileContents
		regsub -all {localparam IN_FILE_B\s*=\s*"[^"]*"} $fileContents "localparam IN_FILE_B = \"$tail_b\"" fileContents
		
		set out_file [string range $tail_r 2 end]
		set out_file "RTL_${out_file}"
		regsub -all {localparam OUT_FILE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE = \"$out_file\"" fileContents
		
		# For dumping AE Response
		set AE_RESPONSE "AE_RESPONSE_${out_file}"
		regsub -all {localparam OUT_FILE_AE\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE = \"$AE_RESPONSE\"" fileContents
		set AE_SKEWNESS "AE_SKEWNESS_${out_file}"
 		regsub -all {localparam OUT_FILE_AE_SKEWNESS\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_AE_SKEWNESS= \"$AE_SKEWNESS\"" fileContents
		# For Dumping DGain Index 
		set DG_INDEX "DGAIN_INDEX_${out_file}"
		regsub -all {localparam OUT_FILE_DG\s*=\s*"[^"]*"} $fileContents "localparam OUT_FILE_DG = \"$DG_INDEX\"" fileContents
		
		set outfile [open $filename w]
		puts -nonewline $outfile $fileContents
		close $outfile
		
		cd $destinationFolder
		launch_simulation
		run $simulation_time ns
		close_sim
		
		
}}}


# set file extension
set fileExtension ".bin"

# append "RTL_" tag to the generated output
set fileList [glob -directory $destinationFolder RTL_*$fileExtension]
foreach file $fileList {
    file rename -force $file [file join $move_to_path [file tail $file]]
}

# Delete extra files from xsim folder
set fileList [glob -nocomplain -directory $destinationFolder {*}[list "In_*$fileExtension" "*.wdb"]]
foreach file $fileList {
	# Delete the file
	file delete $file
	puts "Deleted file: $file"
}

if {$use_py_script} {
    # Exit vivado
	exit
} else {
    # reset pwd 
	cd $rtl_path
}
