For WB, The following parameters are to updated in the tb_isp_top.v corresponding to the parameters used in the testing

	localparam WB_RGAIN = 12'd319; // 1.24609375 in 4.8 format
	localparam WB_BGAIN = 12'd719;

where 12'd319 and 12'd719 are the decimal equivalents of the binary strings provided in the wb_paramters.txt file
in the TV WB folder

The binary strings provided in wb_parameters.txt file can directly be used as follows too

	localparam WB_RGAIN = 12'b110011001100; // 
	localparam WB_BGAIN = 12'b110011001100;

Note: 110011001100 is a dummy value

WB-2 is the TV folder. It contains an RTL_output, RTL_input (for reference only) and python outputs 
The verification script is there to verify one file by comparing python output and RTL output.



