/*************************************************************************
> File Name: tb_isp_top.v
> Description: Test bench for isp top
> Author: 10xEngineers
> Mail: isp@10xengineers.ai
************************************************************************/
`timescale 1ns / 1ps

module tb_isp_top;

  // Input and Output file names ( in the current directory)
	localparam IN_FILE = "R_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
	localparam IN_FILE_R = "R_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
	localparam IN_FILE_G = "G_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
	localparam IN_FILE_B = "B_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
	localparam OUT_FILE = "RTL_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
	
	
	// ISP top module parameters
	localparam BITS_FILE = 16;
	localparam BITS = 10;
	localparam BITS_DIFF = BITS_FILE - BITS;
	localparam SNS_WIDTH = 2592;
	localparam SNS_HEIGHT = 1536;
	localparam CROP_WIDTH = 2592;
	localparam CROP_HEIGHT = 1536;
	localparam BAYER = 1; //0:RGGB 1:GRBG 2:GBRG 3:BGGR
	localparam OECF_TABLE_BITS = BITS;
	localparam OECF_R_LUT = "OECF_R_LUT_INIT.txt";
	localparam OECF_GR_LUT = "OECF_GR_LUT_INIT.txt";
	localparam OECF_GB_LUT = "OECF_GB_LUT_INIT.txt";
	localparam OECF_B_LUT = "OECF_B_LUT_INIT.txt";
	localparam BNR_WEIGHT_BITS = 8;
	localparam DGAIN_ARRAY_SIZE = 100;
	localparam DGAIN_ARRAY_BITS = $clog2(DGAIN_ARRAY_SIZE);
	// AWB Crop setting: for GM crop = [8,8,8,8], RTL crop = [8,8,8+yshift,8-yshift]
	// crop in bayer domain, cannot be changed after synthesis
	localparam AWB_CROP_LEFT = 8;
	localparam AWB_CROP_RIGHT = 8;
	localparam AWB_CROP_TOP = 8+8;
	localparam AWB_CROP_BOTTOM = 8-8;
	localparam GAMMA_TABLE_BITS = BITS;
	localparam GAMMA_R_LUT = "GAMMA_R_LUT_INIT.txt";
	localparam GAMMA_G_LUT = "GAMMA_G_LUT_INIT.txt";
	localparam GAMMA_B_LUT = "GAMMA_B_LUT_INIT.txt";
	localparam SHARP_WEIGHT_BITS = 20;
	localparam NR2D_LUT_SIZE = 32;
	localparam NR2D_WEIGHT_BITS = 5;
	localparam STAT_OUT_BITS = 32;
	localparam STAT_HIST_BITS = 16; //????????(??????)
   	// ISP instantiation of modules
   	`define USE_CROP 1
	`define USE_DPC 1
	`define USE_BLC 1
	`define USE_OECF 1
	`define USE_DGAIN 1
	`define USE_LSC 0
	`define USE_BNR 1
	`define USE_WB 1
	`define USE_DEMOSIC 1
	`define USE_CCM 1
	`define USE_GAMMA 1
	`define USE_CSC 1
	`define USE_SHARP 0
	`define USE_LDCI 0
	`define USE_2DNR 1
	`define USE_STAT_AE 0
	`define USE_AWB 1
	`define USE_AE 1

	// ISP Modules' Enables
	localparam CROP_EN = 0;
	localparam DPC_EN = 0;
	localparam BLC_EN = 0;
	localparam OECF_EN = 0;
	localparam DGAIN_EN = 0;
	localparam BNR_EN = 0;
	localparam WB_EN = 0;
	localparam DEMOSAIC_EN = 0;	
	localparam CCM_EN = 0;
	localparam GAMMA_EN = 1;
	localparam CSC_EN = 1;
	localparam SHARP_EN = 0;
	localparam NR2D_EN = 0;
	localparam STAT_AE_EN = 0;
	localparam AWB_EN = 0;
	localparam AE_EN = 1;
	
	// Tunabale parameters of the ISP ( as inputs to the module)
	localparam DPC_THRESHOLD = 20;
	// BLC and linearization
	localparam BLC_R = 50;
	localparam BLC_GR = 50;
	localparam BLC_GB = 50;
	localparam BLC_B = 50;
	localparam LINEAR_EN = 1;
	localparam LINEAR_R = 16'b0100001101001001;
	localparam LINEAR_GR = 16'b0100001101001001;
	localparam LINEAR_GB = 16'b0100001101001001;
	localparam LINEAR_B = 16'b0100001101001001;
	// BNR
	localparam BNR_SPACE_KERNEL_R = {{8'd0},{8'd3},{8'd7},{8'd3},{8'd0},
									{8'd3},{8'd43},{8'd105},{8'd43},{8'd3},
									{8'd7},{8'd105},{8'd255},{8'd105},{8'd7},
									{8'd3},{8'd43},{8'd105},{8'd43},{8'd3},
									{8'd0},{8'd3},{8'd7},{8'd3},{8'd0}};
	localparam BNR_SPACE_KERNEL_G = {{8'd0},{8'd5},{8'd11},{8'd5},{8'd0},
									{8'd5},{8'd53},{8'd117},{8'd53},{8'd5},
									{8'd11},{8'd117},{8'd255},{8'd117},{8'd11},
									{8'd5},{8'd53},{8'd117},{8'd53},{8'd5},
									{8'd0},{8'd5},{8'd11},{8'd5},{8'd0}};
	localparam BNR_SPACE_KERNEL_B = {{8'd0},{8'd3},{8'd7},{8'd3},{8'd0},
									{8'd3},{8'd43},{8'd105},{8'd43},{8'd3},
									{8'd7},{8'd105},{8'd255},{8'd105},{8'd7},
									{8'd3},{8'd43},{8'd105},{8'd43},{8'd3},
									{8'd0},{8'd3},{8'd7},{8'd3},{8'd0}};
	localparam BNR_COLOR_CURVE_X_R = {{10'd294},{10'd261},{10'd229},{10'd196},{10'd163},{10'd130},{10'd98},{10'd65},{10'd32}};
	localparam BNR_COLOR_CURVE_Y_R = {{8'd51},{8'd72},{8'd96},{8'd125},{8'd155},{8'd186},{8'd213},{8'd236},{8'd250}};
	localparam BNR_COLOR_CURVE_X_G = {{10'd92},{10'd81},{10'd71},{10'd61},{10'd51},{10'd40},{10'd30},{10'd20},{10'd10}};
	localparam BNR_COLOR_CURVE_Y_G = {{8'd51},{8'd73},{8'd97},{8'd125},{8'd155},{8'd188},{8'd215},{8'd236},{8'd250}};
	localparam BNR_COLOR_CURVE_X_B = {{10'd294},{10'd261},{10'd229},{10'd196},{10'd163},{10'd130},{10'd98},{10'd65},{10'd32}};
	localparam BNR_COLOR_CURVE_Y_B = {{8'd51},{8'd72},{8'd96},{8'd125},{8'd155},{8'd186},{8'd213},{8'd236},{8'd250}};
	// Digital gain
	localparam DGAIN_ARRAY = {{8'd100},{8'd99},{8'd98},{8'd97},{8'd96},{8'd95},{8'd94},{8'd93},{8'd92},{8'd91},{8'd90},{8'd89},{8'd88},{8'd87},{8'd86},{8'd85},{8'd84},{8'd83},{8'd82},{8'd81},{8'd80},{8'd79},{8'd78},{8'd77},{8'd76},{8'd75},{8'd74},{8'd73},{8'd72},{8'd71},{8'd70},{8'd69},{8'd68},{8'd67},{8'd66},{8'd65},{8'd64},{8'd63},{8'd62},{8'd61},{8'd60},{8'd59},{8'd58},{8'd57},{8'd56},{8'd55},{8'd54},{8'd53},{8'd52},{8'd51},{8'd50},{8'd49},{8'd48},{8'd47},{8'd46},{8'd45},{8'd44},{8'd43},{8'd42},{8'd41},{8'd40},{8'd39},{8'd38},{8'd37},{8'd36},{8'd35},{8'd34},{8'd33},{8'd32},{8'd31},{8'd30},{8'd29},{8'd28},{8'd27},{8'd26},{8'd25},{8'd24},{8'd23},{8'd22},{8'd21},{8'd20},{8'd19},{8'd18},{8'd17},{8'd16},{8'd15},{8'd14},{8'd13},{8'd12},{8'd11},{8'd10},{8'd9},{8'd8},{8'd7},{8'd6},{8'd5},{8'd4},{8'd3},{8'd2},{8'd1}}; // [1, 2, 4, 6, 8, 10, 12, 16, 32, 64]
	localparam DGAIN_ISMANUAL = 1;
	localparam DGAIN_MAN_INDEX = 0;
	// White Balance
	localparam WB_RGAIN = 12'b000100111111; // 1.24609375 in 4.8 format
	localparam WB_BGAIN = 12'b001011001111;
	// CCM
	localparam CCM_RR = 16'd1700;	   
	localparam CCM_RG = -1*(16'd540); 	
	localparam CCM_RB = -1*(16'd136);
	localparam CCM_GR =  -1*(16'd418); 	
	localparam CCM_GG = 16'd1526; 	    
	localparam CCM_GB = -1*(16'd84);
	localparam CCM_BR =  -1*(16'd56);	
	localparam CCM_BG = -1*(16'd1680);    
	localparam CCM_BB = 16'd2760;
	// CSC
	localparam CSC_CONV_STD = 2'd2;
	// SHARP
	localparam SHARPEN_STRENGTH = 12'b001110011001;
	localparam LUMA_KERNEL = {{20'd12659},{20'd11005},{20'd9958},{20'd9378},{20'd9192},{20'd9378},{20'd9958},{20'd11005},{20'd12659},
							  {20'd11005},{20'd9568},{20'd8657},{20'd8153},{20'd7991},{20'd8153},{20'd8657},{20'd9568},{20'd11005},
							  {20'd9958},{20'd8657},{20'd7833},{20'd7377},{20'd7231},{20'd7377},{20'd7833},{20'd8657},{20'd9958},
							  {20'd9378},{20'd8153},{20'd7377},{20'd6947},{20'd6810},{20'd6947},{20'd7377},{20'd8153},{20'd9378},
							  {20'd9192},{20'd7991},{20'd7231},{20'd6810},{20'd6675},{20'd6810},{20'd7231},{20'd7991},{20'd9192},
							  {20'd9378},{20'd8153},{20'd7377},{20'd6947},{20'd6810},{20'd6947},{20'd7377},{20'd8153},{20'd9378},
							  {20'd9958},{20'd8657},{20'd7833},{20'd7377},{20'd7231},{20'd7377},{20'd7833},{20'd8657},{20'd9958},
							  {20'd11005},{20'd9568},{20'd8657},{20'd8153},{20'd7991},{20'd8153},{20'd8657},{20'd9568},{20'd11005},
							  {20'd12659},{20'd11005},{20'd9958},{20'd9378},{20'd9192},{20'd9378},{20'd9958},{20'd11005},{20'd12659}};
	// 2DNR
	localparam NR2D_DIFF = {{8'd255},{8'd246},{8'd238},{8'd230},{8'd222},{8'd213},{8'd205},{8'd197},{8'd189},{8'd180},{8'd172},{8'd164},{8'd156},{8'd148},{8'd139},{8'd131},{8'd123},{8'd115},{8'd106},{8'd98},{8'd90},{8'd82},{8'd74},{8'd65},{8'd57},{8'd49},{8'd41},{8'd32},{8'd24},{8'd16},{8'd8},{8'd0}};
	localparam NR2D_WEIGHT = {{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd0},{5'd2},{5'd31}};
	// Auto Exposure
	localparam STAT_AE_RECT_X = 0;
	localparam STAT_AE_RECT_Y = 0;
	localparam STAT_AE_RECT_W = 0;
	localparam STAT_AE_RECT_H = 0;
	// Auto White Balance
//	localparam AWB_MIN_PERCENTAGE = 5;
//    localparam AWB_MAX_PERCENTAGE = 5;
    localparam AWB_UNDEREXPOSED_LIMIT = 51;
    localparam AWB_OVEREXPOSED_LIMIT = 972;
    localparam AWB_FRAMES = 1;
    // Auto Exposure
	// AE Crop setting: for GM crop = [12,12,12,12], RTL crop = [12,12,12+yshift,12-yshift]
	// crop in RGB domain, can be changed after synthesis
	localparam AE_CROP_LEFT = 12;
	localparam AE_CROP_RIGHT = 12;
	localparam AE_CROP_TOP = 12;
	localparam AE_CROP_BOTTOM = 12;
	localparam CENTRE_ILLUMINANCE = 90;
	localparam SKEWNESS = 230;
   	
	//****************************************************
	//********************** File2DVP *********************
    // pclk and reset generation
	reg rst_n;
	reg pclk;
	wire dvp_clk_out,dvp_href_out,dvp_vsync_out;
	wire [BITS_FILE-1:0] dvp_out_raw;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	SNS_WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	SNS_HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp(
		.xclk(pclk),
		.rst_n(rst_n), 
		.pclk(dvp_clk_out),
		.href(dvp_href_out), 
		.hsync(),
		.vsync(dvp_vsync_out),
		.data(dvp_out_raw)
	);
	
	wire dvp_href_rgb_out,dvp_vsync_rgb_out;
	wire [BITS_FILE-1:0] dvp_out_r;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_R,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	SNS_WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	SNS_HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_r(
		.xclk(pclk), .rst_n(rst_n), .pclk(), .href(dvp_href_rgb_out), .hsync(),	.vsync(dvp_vsync_rgb_out),
		.data(dvp_out_r)
	);
	
	wire [BITS_FILE-1:0] dvp_out_g;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_G,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	SNS_WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	SNS_HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_g(
		.xclk(pclk), .rst_n(rst_n), .pclk(), .href(), .hsync(),	.vsync(),
		.data(dvp_out_g)
	);
	
	wire [BITS_FILE-1:0] dvp_out_b;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_B,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	SNS_WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	SNS_HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_b(
		.xclk(pclk), .rst_n(rst_n), .pclk(), .href(), .hsync(),	.vsync(),
		.data(dvp_out_b)
	);
	
    //****************************************************
    //********************** ISP *************************
    //********************** Inputs **********************
	// RGB input select
	reg rgb_inp_en;
	// Module Enable Registers 
	reg crop_en, dpc_en, blc_en, linear_en, oecf_en, bnr_en, dgain_en, demosic_en, wb_en, ccm_en, csc_en, gamma_en, nr2d_en, sharp_en, stat_ae_en, awb_en, ae_en;
	// Registers for inputs of DPC
	reg [BITS-1:0] dpc_threshold;
	// Registers for BLC and Linearization
	reg [BITS-1:0] blc_r, blc_gr, blc_gb, blc_b;
	reg [15:0] linear_r, linear_gr, linear_gb, linear_b;
	// Registers for updating OECF LUTs
	reg r_table_clk, gr_table_clk, gb_table_clk, b_table_clk;
	reg r_table_wen, gr_table_wen, gb_table_wen, b_table_wen;
	reg r_table_ren, gr_table_ren, gb_table_ren, b_table_ren;
	reg [OECF_TABLE_BITS-1:0] r_table_addr, gr_table_addr, gb_table_addr, b_table_addr;
	reg [OECF_TABLE_BITS-1:0] r_table_wdata, gr_table_wdata, gb_table_wdata, b_table_wdata;
	// Register for BNR level
	reg [5*5*BNR_WEIGHT_BITS-1:0] bnr_space_kernel_r;
	reg [5*5*BNR_WEIGHT_BITS-1:0] bnr_space_kernel_g;
	reg [5*5*BNR_WEIGHT_BITS-1:0] bnr_space_kernel_b;
	reg [9*BITS-1:0]              bnr_color_curve_x_r;
	reg [9*BNR_WEIGHT_BITS-1:0]   bnr_color_curve_y_r;
	reg [9*BITS-1:0]              bnr_color_curve_x_g;
	reg [9*BNR_WEIGHT_BITS-1:0]   bnr_color_curve_y_g;
	reg [9*BITS-1:0]              bnr_color_curve_x_b;
	reg [9*BNR_WEIGHT_BITS-1:0]   bnr_color_curve_y_b;
	// Register for DG, this register may be removed after AE implementation 
	reg [DGAIN_ARRAY_SIZE*8-1:0] dgain_array;
	reg dgain_isManual;
	reg [DGAIN_ARRAY_BITS-1:0] dgain_man_index;
	// Registers for While Balance
	reg [11:0] wb_rgain, wb_bgain;
	// Registers for CCM
	reg [15:0] ccm_rr, ccm_rg, ccm_rb;
	reg [15:0] ccm_gr, ccm_gg, ccm_gb;
	reg [15:0] ccm_br, ccm_bg, ccm_bb;
	// Registers for GAMMA
	reg gamma_table_r_clk, gamma_table_g_clk, gamma_table_b_clk;
	reg gamma_table_r_wen, gamma_table_g_wen, gamma_table_b_wen;
	reg gamma_table_r_ren, gamma_table_g_ren, gamma_table_b_ren;
	reg [GAMMA_TABLE_BITS-1:0] gamma_table_r_addr, gamma_table_g_addr, gamma_table_b_addr;
	reg [GAMMA_TABLE_BITS-1:0] gamma_table_r_wdata, gamma_table_g_wdata, gamma_table_b_wdata;
	
	reg [1:0] in_conv_standard;
	// Registers for Sharpen
	reg [9*9*SHARP_WEIGHT_BITS-1:0] luma_kernel;
    reg [11:0] sharpen_strength;
	// Registers for 2DNR module
	reg [NR2D_LUT_SIZE*8-1:0] nr2d_diff; // lut_size * bitwidth (8 is fixed)
	reg [NR2D_LUT_SIZE*NR2D_WEIGHT_BITS-1:0] nr2d_weight;
	// Registers for STAT_AE
	reg [15:0] stat_ae_rect_x;
	reg [15:0] stat_ae_rect_y;
	reg [15:0] stat_ae_rect_w;
	reg [15:0] stat_ae_rect_h;
	// Registers for AE
	reg [7:0] center_illuminance;
	reg [15:0] skewness;
	reg [11:0] ae_crop_left;
	reg [11:0] ae_crop_right;
	reg [11:0] ae_crop_top;
	reg [11:0] ae_crop_bottom;
	// Registers for STAT_AWB
	reg [BITS-1:0] awb_min_percentage;
	reg [BITS-1:0] awb_max_percentage;
	reg [BITS-1:0] awb_underexposed_limit;
	reg [BITS-1:0] awb_overexposed_limit;
	reg [BITS-1:0] awb_frames;
	reg stat_awb_hist_clk;
	reg stat_awb_hist_out;
	reg [STAT_HIST_BITS+1:0] stat_awb_hist_addr;
	//****************************************************
	//********************** Outputs *********************
	// Main output of the ISP module
	wire out_href, out_vsync;
	wire [7:0] out_y, out_u, out_v;
	// Output till Gamma Module of the ISP
	wire out_gamma_href, out_gamma_vsync;
	wire [BITS-1:0] out_gamma_r, out_gamma_g, out_gamma_b;
	// OECF LUTs ports for reading the table values
	wire [OECF_TABLE_BITS-1:0] r_table_rdata, gr_table_rdata, gb_table_rdata, b_table_rdata;
	// DG
	wire [DGAIN_ARRAY_BITS-1:0] dgain_index_out; 
	// GAMMA LUT port for reading the table
	wire [GAMMA_TABLE_BITS-1:0] gamma_table_r_rdata, gamma_table_g_rdata, gamma_table_b_rdata;
	//AE
	wire [1:0] ae_response;
	wire [1:0] ae_response_debug;
	wire [15:0] ae_result_skewness;
	wire ae_done;
	/*
	//===== AE debug ports ======//
	wire [23:0] ae_cropped_size;
	wire [40:0] sum_pix_square;
	wire [50:0] sum_pix_cube;
	wire [63:0] div_out_m_2;
	wire [63:0] div_out_m_3;
	wire [63:0] div_out_sqrt_fsm;
	wire [62:0] sqrt_fsm_out_sqrt;
	wire [63:0] div_out_ae_skewness;
	wire SQRT_FSM_EN;
	wire SQRT_FSM_DIV_EN;
	wire SQRT_FSM_DIV_DONE;
	wire SQRT_FSM_DONE;
	//===== AE debug ports ======//
	*/
	// STAT_AWB outputs
	wire [11:0] final_r_gain,final_b_gain;
	//****************************************************
	// *******Instantiate the Unit Under Test (UUT)*******
	isp_top	#(
	  /*BITS 					*/  BITS,
	  /*SNS_WIDTH 				*/  SNS_WIDTH,
	  /*SNS_HEIGHT 				*/  SNS_HEIGHT,
	  /*CROP_WIDTH 				*/  CROP_WIDTH,
	  /*CROP_HEIGHT 			*/  CROP_HEIGHT,
	  /*BAYER 					*/  BAYER,
	  /*OECF_TABLE_BITS         */  BITS,
	  /*OECF_R_LUT              */  OECF_R_LUT,
	  /*OECF_GR_LUT             */  OECF_GR_LUT,
	  /*OECF_GB_LUT             */  OECF_GB_LUT,
	  /*OECF_B_LUT              */  OECF_B_LUT,
	  /*BNR_WEIGHT_BITS         */  BNR_WEIGHT_BITS,
	  /*DGAIN_ARRAY_SIZE        */  DGAIN_ARRAY_SIZE,
	  /*DGAIN_ARRAY_BITS        */  DGAIN_ARRAY_BITS,
	  /*AWB_CROP LEFT           */  AWB_CROP_LEFT,
	  /*AWB_CROP RIGHT          */  AWB_CROP_RIGHT,
	  /*AWB_CROP TOP            */  AWB_CROP_TOP,
	  /*AWB_CROP BOTTOM         */  AWB_CROP_BOTTOM,
	  /*AE_CROP LEFT              	AE_CROP_LEFT,
	  /*AE_CROP RIGHT             	AE_CROP_RIGHT,
	  /*AE_CROP TOP               	AE_CROP_TOP,
	  /*AE_CROP BOTTOM            	AE_CROP_BOTTOM,*/
	  /*GAMMA_TABLE_BITS 	    */  GAMMA_TABLE_BITS,
	  /*GAMMA_R_LUT             */  GAMMA_R_LUT,
	  /*GAMMA_G_LUT             */  GAMMA_G_LUT,
	  /*GAMMA_B_LUT             */  GAMMA_B_LUT,
	  /*SHARP_WEIGHT_BITS       */  SHARP_WEIGHT_BITS,
	  /*NR2d_WEIGHTS_BITS       */  NR2D_WEIGHT_BITS,
	  /*STAT_OUT_BITS 		    */  STAT_OUT_BITS,
	  /*STAT_HIST_BITS 		    */  STAT_HIST_BITS,
	  /*USE_CROP				*/  `USE_CROP,
	  /*USE_DPC					*/  `USE_DPC,
	  /*USE_BLC					*/	`USE_BLC,
	  /*USE_OECF				*/	`USE_OECF,	  
	  /*USE_DGAIN				*/  `USE_DGAIN,
	  /*USE_LSC    				*/  `USE_LSC,
	  /*USE_BNR					*/	`USE_BNR,					
	  /*USE_WB					*/  `USE_WB,
	  /*USE_DEMOSIC			    */  `USE_DEMOSIC,
	  /*USE_CCM					*/  `USE_CCM,
	  /*USE_GAMMA				*/  `USE_GAMMA,
	  /*USE_CSC					*/  `USE_CSC, 
	  /*USE_SHARP               */  `USE_SHARP,
	  /*USE_LDCI				*/  `USE_LDCI,
	  /*USE_2DNR				*/  `USE_2DNR,
	  /*USE_STAT_AE			    */  `USE_STAT_AE,
	  /*USE_STAT_AWB			*/  `USE_AWB,
	  /*USE_AE					*/	`USE_AE
	 )
	isp_top_i0(
		// Clock and rest
		.pclk(dvp_clk_out), 
		.rst_n(rst_n), 
		// DVP input
		.in_href(dvp_href_out),	.in_vsync(dvp_vsync_out), .in_raw(dvp_out_raw[BITS-1:0]),
		// DVP 3 channel input
		.in_href_rgb(dvp_href_rgb_out),	.in_vsync_rgb(dvp_vsync_rgb_out), .in_r(dvp_out_r), .in_g(dvp_out_g), .in_b(dvp_out_b),  						 
		// DVP output
		.out_href(out_href), .out_vsync(out_vsync), .out_y(out_y), .out_u(out_u), .out_v(out_v), 	 
		// DVP Gamma output
		.out_gamma_href(out_gamma_href), .out_gamma_vsync(out_gamma_vsync), .out_gamma_b(out_gamma_b), .out_gamma_g(out_gamma_g), .out_gamma_r(out_gamma_r), 	 
		// Enable 3 channel input from outside
		.rgb_inp_en(rgb_inp_en),
		// Enable signals
		.crop_en(crop_en), .dpc_en(dpc_en), .blc_en(blc_en), .bnr_en(bnr_en), .dgain_en(dgain_en),                    
		.demosic_en(demosic_en), .oecf_en(oecf_en), .wb_en(wb_en), 
		.ccm_en(ccm_en), .csc_en(csc_en), .gamma_en(gamma_en), 
		.nr2d_en(nr2d_en), .sharp_en(sharp_en), .stat_ae_en(stat_ae_en), .awb_en(awb_en), .ae_en(ae_en),  
		// DPC
		.dpc_threshold(dpc_threshold),
		// BLC and Linearization
		.blc_r(blc_r), .blc_gr(blc_gr), .blc_gb(blc_gb), .blc_b(blc_b), .linear_en(linear_en),
		.linear_r(linear_r), .linear_gr(linear_gr), .linear_gb(linear_gb), .linear_b(linear_b),
		// OECF
		.r_table_clk(r_table_clk), .gr_table_clk(gr_table_clk), .gb_table_clk(gb_table_clk), .b_table_clk(b_table_clk),
		.r_table_wen(r_table_wen), .gr_table_wen(gr_table_wen), .gb_table_wen(gb_table_wen), .b_table_wen(b_table_wen),
		.r_table_ren(r_table_ren), .gr_table_ren(gr_table_ren), .gb_table_ren(gb_table_ren), .b_table_ren(b_table_ren),
		.r_table_addr(r_table_addr), .gr_table_addr(gr_table_addr), .gb_table_addr(gb_table_addr), .b_table_addr(b_table_addr),
		.r_table_wdata(r_table_wdata), .gr_table_wdata(gr_table_wdata), .gb_table_wdata(gb_table_wdata), .b_table_wdata(b_table_wdata),
		.r_table_rdata(r_table_rdata), .gr_table_rdata(gr_table_rdata), .gb_table_rdata(gb_table_rdata), .b_table_rdata(b_table_rdata),
		// BNR
		.bnr_space_kernel_r(bnr_space_kernel_r),.bnr_space_kernel_g(bnr_space_kernel_g), .bnr_space_kernel_b(bnr_space_kernel_b),
		.bnr_color_curve_x_r(bnr_color_curve_x_r), .bnr_color_curve_y_r(bnr_color_curve_y_r),
		.bnr_color_curve_x_g(bnr_color_curve_x_g), .bnr_color_curve_y_g(bnr_color_curve_y_g),
		.bnr_color_curve_x_b(bnr_color_curve_x_b), .bnr_color_curve_y_b(bnr_color_curve_y_b), 
		// DG
		.dgain_array(dgain_array),
		.dgain_isManual(dgain_isManual),
		.dgain_man_index(dgain_man_index),
		.dgain_index_out(dgain_index_out),
		// WB
		.wb_rgain(wb_rgain), .wb_bgain(wb_bgain), 
		// CCM
		.ccm_rr(ccm_rr), .ccm_rg(ccm_rg), .ccm_rb(ccm_rb), 
		.ccm_gr(ccm_gr), .ccm_gg(ccm_gg), .ccm_gb(ccm_gb), 
		.ccm_br(ccm_br), .ccm_bg(ccm_bg), .ccm_bb(ccm_bb),
		// GAMMA
		.gamma_table_r_clk(gamma_table_r_clk), .gamma_table_r_wen(gamma_table_r_wen), .gamma_table_r_ren(gamma_table_r_ren), .gamma_table_r_addr(gamma_table_r_addr), .gamma_table_r_wdata(gamma_table_r_wdata), .gamma_table_r_rdata(gamma_table_r_rdata),
		.gamma_table_g_clk(gamma_table_g_clk), .gamma_table_g_wen(gamma_table_g_wen), .gamma_table_g_ren(gamma_table_g_ren), .gamma_table_g_addr(gamma_table_g_addr), .gamma_table_g_wdata(gamma_table_g_wdata), .gamma_table_g_rdata(gamma_table_g_rdata),
		.gamma_table_b_clk(gamma_table_b_clk), .gamma_table_b_wen(gamma_table_b_wen), .gamma_table_b_ren(gamma_table_b_ren), .gamma_table_b_addr(gamma_table_b_addr), .gamma_table_b_wdata(gamma_table_b_wdata), .gamma_table_b_rdata(gamma_table_b_rdata),
		//CSC
		.in_conv_standard(in_conv_standard),
		// SHARP
		.luma_kernel(luma_kernel),
        .sharpen_strength(sharpen_strength),
		// 2DNR
		.nr2d_diff(nr2d_diff), .nr2d_weight(nr2d_weight), 
		// AE
		.center_illuminance(center_illuminance),
        .skewness(skewness),
		.ae_crop_left(ae_crop_left),
		.ae_crop_right(ae_crop_right),
		.ae_crop_top(ae_crop_top),
		.ae_crop_bottom(ae_crop_bottom),
        .ae_response(ae_response),
        .ae_result_skewness(ae_result_skewness),
        .ae_response_debug(ae_response_debug),
		.ae_done(ae_done),
		/*
		//===== AE debug ports =====//
		.cropped_size(ae_cropped_size),
		.sum_pix_square(sum_pix_square),
		.sum_pix_cube(sum_pix_cube),
		.div_out_m_2(div_out_m_2),
		.div_out_m_3(div_out_m_3),
		.div_out_sqrt_fsm(div_out_sqrt_fsm),
		.sqrt_fsm_out_sqrt(sqrt_fsm_out_sqrt),
		.div_out_ae_skewness(div_out_ae_skewness),
		.SQRT_FSM_EN(SQRT_FSM_EN),
		.SQRT_FSM_DIV_EN(SQRT_FSM_DIV_EN),
		.SQRT_FSM_DIV_DONE(SQRT_FSM_DIV_DONE),
		.SQRT_FSM_DONE(SQRT_FSM_DONE),
		//===== AE debug ports =====//
		*/
      	// AWB
		.awb_underexposed_limit(awb_underexposed_limit), .awb_overexposed_limit(awb_overexposed_limit), .awb_frames(awb_frames), .final_r_gain(final_r_gain), .final_b_gain(final_b_gain)
	);
   
	//*****************************************************
	//********************** DVP2File *********************
    // Take outputs from the ISP and convert it to Binary file
    generate
	if (CSC_EN | NR2D_EN) begin :csc_onwards
	tb_dvp_to_file
	   #(
		  /*FILE 		*/ OUT_FILE,
		  /*BITS 		*/	16*3  // 3 x BITS  for three channels       
	    )
	   dvp2file
	   (
		  .pclk(dvp_clk_out), 
		  .rst_n(rst_n),
		  .href(out_href),
		  .vsync(out_vsync),
		  .data({{8'd0,out_v}, {8'd0,out_u}, {8'd0,out_y}})
		);	
	end
	else begin :before_csc
	if (BITS_DIFF == 0) begin 
	tb_dvp_to_file
	#(
		/*FILE 		*/ OUT_FILE,
		/*BITS 		*/	BITS*3  // 3 x BITS  for three channels       
	 )
	dvp2file
	(
		.pclk(dvp_clk_out), 
		.rst_n(rst_n),
		.href(out_gamma_href),
		.vsync(out_gamma_vsync),
		.data({out_gamma_b,out_gamma_g,out_gamma_r})
	);
	end else begin
	   tb_dvp_to_file
	   #(
		  /*FILE 		*/ OUT_FILE,
		  /*BITS 		*/	BITS_FILE*3  // 3 x BITS  for three channels       
	    )
	   dvp2file
	   (
		  .pclk(dvp_clk_out), 
		  .rst_n(rst_n),
		  .href(out_gamma_href),
		  .vsync(out_gamma_vsync),
		  .data({ {BITS_DIFF{1'b0}},out_gamma_b, {BITS_DIFF{1'b0}},out_gamma_g, {BITS_DIFF{1'b0}},out_gamma_r})
	   );
	  end
	 end
endgenerate

localparam OUT_FILE_rgain = "rgain_RTL_In_crop_Outdoor1-10bit-GRBG.bin";
localparam OUT_FILE_bgain = "bgain_RTL_In_crop_Outdoor1-10bit-GRBG.bin";
reg prev_v_sync;
    always @ (posedge pclk or negedge rst_n) begin
        if (!rst_n) 
            prev_v_sync <= 0;
       else
            prev_v_sync <= out_vsync;
    end
wire [BITS+3:0] writer;
wire [BITS+3:0] writeb;
assign writer = {4'd0,final_r_gain};
assign writeb = {4'd0,final_b_gain};
integer fd, c;
	always @(posedge pclk or negedge rst_n) begin
		if (!rst_n)
			fd = $fopen(OUT_FILE_rgain, "wb");
		else if (prev_v_sync & (~out_vsync))		//VSYNC falling edge
			for (c = 0; c < 16/8; c = c + 1)
				$fwrite(fd, "%c", writer[(c*8)+:8]);
		else if (out_vsync)
			$fflush(fd);
	end
integer fd1, c1;
    always @(posedge pclk or negedge rst_n) begin
        if (!rst_n)
            fd1 = $fopen(OUT_FILE_bgain, "wb");
        else if (prev_v_sync & (~out_vsync))		//VSYNC falling edge
            for (c1 = 0; c1 < 16/8; c1 = c1 + 1)
                $fwrite(fd1, "%c", writeb[(c1*8)+:8]);
        else if (out_vsync)
            $fflush(fd1);
    end
    //File dumping for AE and updated gain index for DG
reg pprev_v_sync, v_sync_3rdLast;
    always @ (posedge pclk or negedge rst_n) begin
        if (!rst_n) begin
            pprev_v_sync <= 0;
            v_sync_3rdLast <= 0;
            end
       else begin
            pprev_v_sync <= prev_v_sync;
            v_sync_3rdLast <= pprev_v_sync;
            end
    end
	
	reg ae_done_delay;
	always @(posedge pclk or negedge rst_n) begin
		if (!rst_n) begin
			ae_done_delay <= 1'b0;
		end
		else begin
			ae_done_delay <= ae_done;
		end
	end
localparam OUT_FILE_AE = "AE_RESPONSE_RTL_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
localparam OUT_FILE_AE_SKEWNESS= "AE_SKEWNESS_RTL_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
localparam OUT_FILE_DG = "DGAIN_INDEX_RTL_In_color_correction_matrix_Indoor1_2592x1536_10bit_GRBG_0.bin";
    wire [15:0] ae, dg_index;
    assign dg_index = {12'd0,dgain_index_out};
    assign ae = {14'd0,ae_response_debug};
integer fd11, c11;
        always @(posedge pclk or negedge rst_n) begin
            if (!rst_n)
                fd11 = $fopen(OUT_FILE_AE, "wb");
            else if (ae_done)						//prev: prev_v_sync & (~pprev_v_sync)
                for (c11 = 0; c11 < 16/8; c11 = c11 + 1)
                    $fwrite(fd11, "%c", ae[(c11*8)+:8]);
            else if (out_vsync)
                $fflush(fd11);
        end
        
integer fd_ae, c_ae;
        always @(posedge pclk or negedge rst_n) begin
            if (!rst_n)
                fd_ae = $fopen(OUT_FILE_AE_SKEWNESS, "wb");
            else if (ae_done)						//prev: prev_v_sync & (~pprev_v_sync)
                for (c_ae = 0; c_ae < 16/8; c_ae = c_ae + 1)
                    $fwrite(fd_ae, "%c", ae_result_skewness[(c_ae*8)+:8]);
            else if (out_vsync)
                $fflush(fd_ae);
        end
integer f_dg, c_dg;
        always @(posedge pclk or negedge rst_n) begin
            if (!rst_n)
                f_dg = $fopen(OUT_FILE_DG, "wb");
            else if (ae_done_delay)					//prev: pprev_v_sync & (~v_sync_3rdLast)
                for (c_dg = 0; c_dg < 16/8; c_dg = c_dg + 1)
                    $fwrite(f_dg, "%c", dg_index[(c_dg*8)+:8]);
            else if (out_vsync)
                $fflush(f_dg);
        end
  //****************************************************
  //********************** Stimulus ********************
initial begin
		// rgb input enable
		rgb_inp_en = 1;
		
		// Enabling modules

		crop_en = CROP_EN;
		dpc_en = DPC_EN;
		blc_en = BLC_EN;
		linear_en = LINEAR_EN;
		oecf_en = OECF_EN;
		bnr_en = BNR_EN;
		dgain_en = DGAIN_EN;
		demosic_en = DEMOSAIC_EN;
		wb_en = WB_EN; 
		ccm_en = CCM_EN;
		csc_en = CSC_EN;
		sharp_en = SHARP_EN;
		gamma_en = GAMMA_EN;
		nr2d_en = NR2D_EN;
		stat_ae_en = STAT_AE_EN;
		awb_en = AWB_EN;
		ae_en = AE_EN;
		// ISP parameters assignment
		// BLC
		dpc_threshold = DPC_THRESHOLD;
		// BLC
		blc_r = BLC_R;
		blc_gr = BLC_GR;
		blc_gb = BLC_GB;
		blc_b = BLC_B;
		linear_r = LINEAR_R;
		linear_gr = LINEAR_GR;
		linear_gb = LINEAR_GB;
		linear_b = LINEAR_B;
		// OECF
		r_table_clk = 0; gr_table_clk = 0; gb_table_clk = 0; b_table_clk = 0;
		r_table_wen = 0; gr_table_wen = 0; gb_table_wen = 0; b_table_wen = 0;
		r_table_ren = 1; gr_table_ren = 1; gb_table_ren = 1; b_table_ren = 1;
		r_table_addr = 0; gr_table_addr = 0; gb_table_addr = 0; b_table_addr = 0;
		r_table_wdata = 0; gr_table_wdata =0; gb_table_wdata = 0; b_table_wdata = 0;
		// BNR
		bnr_space_kernel_r = BNR_SPACE_KERNEL_R;
		bnr_space_kernel_g = BNR_SPACE_KERNEL_G;
		bnr_space_kernel_b = BNR_SPACE_KERNEL_B;
		bnr_color_curve_x_r = BNR_COLOR_CURVE_X_R;
		bnr_color_curve_y_r = BNR_COLOR_CURVE_Y_R;
		bnr_color_curve_x_g = BNR_COLOR_CURVE_X_G;
		bnr_color_curve_y_g = BNR_COLOR_CURVE_Y_G;
		bnr_color_curve_x_b = BNR_COLOR_CURVE_X_B;
		bnr_color_curve_y_b = BNR_COLOR_CURVE_Y_B;
		// DG
		dgain_array = DGAIN_ARRAY;
		dgain_isManual = DGAIN_ISMANUAL;
		dgain_man_index = DGAIN_MAN_INDEX;
		// WB
		wb_rgain = WB_RGAIN;
		wb_bgain = WB_BGAIN;
		// CCM
		ccm_rr = CCM_RR; ccm_rg = CCM_RG; ccm_rb = CCM_RB;
		ccm_gr = CCM_GR; ccm_gg = CCM_GG; ccm_gb = CCM_GB;
		ccm_br = CCM_BR; ccm_bg = CCM_BG; ccm_bb = CCM_BB;
		// GAMMA
		gamma_table_r_clk = 0; gamma_table_g_clk = 0; gamma_table_b_clk = 0;
		gamma_table_r_wen = 0; gamma_table_g_wen = 0; gamma_table_b_wen = 0;
		gamma_table_r_ren = 1; gamma_table_g_ren = 1; gamma_table_b_ren = 1;
		gamma_table_r_addr = 0; gamma_table_r_addr = 0; gamma_table_r_addr = 0;
		gamma_table_r_wdata = 0; gamma_table_r_wdata = 0; gamma_table_r_wdata = 0;
		// CSC
		in_conv_standard = CSC_CONV_STD;
		// SHARP
		luma_kernel = LUMA_KERNEL;
		sharpen_strength = SHARPEN_STRENGTH;
		// 2DNR
		nr2d_diff = NR2D_DIFF;
		nr2d_weight = NR2D_WEIGHT;
		// AE
		center_illuminance = CENTRE_ILLUMINANCE;
		skewness = SKEWNESS;
		ae_crop_left = AE_CROP_LEFT;
		ae_crop_right = AE_CROP_RIGHT;
		ae_crop_top = AE_CROP_TOP;
		ae_crop_bottom = AE_CROP_BOTTOM;
		// AWB
//		awb_min_percentage = AWB_MIN_PERCENTAGE;
//        awb_max_percentage = AWB_MAX_PERCENTAGE;
        awb_frames = AWB_FRAMES;
        awb_underexposed_limit = AWB_UNDEREXPOSED_LIMIT;
        awb_overexposed_limit = AWB_OVEREXPOSED_LIMIT;
		// STAT_AWB
		stat_awb_hist_clk = 0;
		stat_awb_hist_out = 0;
		stat_awb_hist_addr = 0;
		// Reset and clock generation
		rst_n = 0;
		pclk = 0;
		#20
		rst_n = 1;
		// commented out to enable post-frame processing while VSYNC is high, as in AE, AWB
		//#83000000
		//$finish;
      end
      
// ********************* Clock generation*************
always #10 begin
pclk = ~pclk;	
r_table_clk = ~r_table_clk;
gr_table_clk = ~gr_table_clk;
gb_table_clk = ~gb_table_clk; 
b_table_clk = ~b_table_clk;
end
endmodule