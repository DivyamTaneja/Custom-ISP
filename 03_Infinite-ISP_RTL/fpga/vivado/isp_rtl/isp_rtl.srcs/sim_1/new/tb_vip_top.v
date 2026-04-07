/*************************************************************************
> File Name: tb_vip_top.v
> Description: Test bench for vip top
> Author: 10xEngineers
> Mail: isp@10xengineers.ai
************************************************************************/
`timescale 1ns / 1ps


module tb_vip_top;

// File names 
localparam IN_FILE_R = "R_In_scale_Indoor1_2592x1536_10bit_GRBG_0.bin"; // V
localparam IN_FILE_G = "G_In_scale_Indoor1_2592x1536_10bit_GRBG_0.bin"; // U
localparam IN_FILE_B = "B_In_scale_Indoor1_2592x1536_10bit_GRBG_0.bin"; // Y
localparam OUT_FILE = "RTL_In_scale_Indoor1_2592x1536_10bit_GRBG_0.bin";

// VIP top module parameters
localparam BITS_FILE = 16;
localparam BITS = 8;
localparam WIDTH = 2592;
localparam HEIGHT = 1536;


// Instantiation of VIP blocks
`define USE_HIST_EQU 	    0
`define USE_SOBEL   	    0
`define USE_RGBC     	    1
`define USE_IRC   		    1
`define USE_OSD			    1
`define USE_SCALE   	    1
`define USE_YUVConvFormat   1
// Enability of VIP blocks 
localparam HIST_EQU_EN = 0;
localparam SOBEL_EN = 0;
localparam RGBC_EN = 0;
localparam IRC_EN = 0;
localparam OSD_EN = 0;
localparam SCALE_EN = 0;
localparam YUVConvFormat_EN = 1;
// Tunable parameters of VIP
// HIST EQU
localparam EQU_MIN = 0;
localparam EQU_MAX = 255;
// YUV-RGB
localparam IN_CONV_STANDARD = 2;
// IRC
localparam IRC_OUTPUT = 1;  // 1 = 1920*1080, 2 = 1920*1440 else 1920*1080
localparam CROP_X = 40;	// row no. = [0 INPUT_WIDTH]
localparam CROP_Y = 40;	// column no. = [0 INPUT_HEIGHT]
// SCALE
// stage-1: downscale factor
localparam SCALE_W = 1;
localparam SCALE_H = 1;
// stage-2: internal crop parameters
localparam S_IN_CROP_W = 640;
localparam S_IN_CROP_H = 360;
localparam S_OUT_CROP_W = 640;
localparam S_OUT_CROP_H = 360;
// OSD
localparam OSD_X = 50;
localparam OSD_Y = 50;
localparam OSD_W = 128;
localparam OSD_H = 64;
localparam OSD_COLOR_FG = 24'h05aa0; //24'h00A05A (10x logo Blue color)  rbg format
localparam OSD_COLOR_BG = 24'hffffff; // 24'hFFFFFF (White Background)
localparam ALPHA = 50;
localparam OSD_RAM_ADDR_BITS = 9;
localparam OSD_RAM_DATA_BITS = 32;
// YUV444TO422
localparam YUV444TO422_Value = 1; // 0 = Output as 444, 1 = Output as 422

    //****************************************************
	//********************** File2DVP *********************
    // pclk and reset generation
	reg rst_n;
	reg pclk;
	wire dvp_clk_out,dvp_href_out,dvp_vsync_out;
	wire [BITS_FILE-1:0] dvp_out_y;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_R,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_r(
		.xclk(pclk), .rst_n(rst_n), .pclk(dvp_clk_out), .href(dvp_href_out), .hsync(),	.vsync(dvp_vsync_out),
		.data(dvp_out_y)
	);
	
	wire [BITS_FILE-1:0] dvp_out_u;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_G,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_u(
		.xclk(pclk), .rst_n(rst_n), .pclk(), .href(), .hsync(),	.vsync(),
		.data(dvp_out_u)
	);
	
	wire [BITS_FILE-1:0] dvp_out_v;
	tb_file_to_dvp
	#(
		/*FILE 		*/ IN_FILE_B,
		/*BITS 		*/	BITS_FILE,   				
		/*H_FRONT 	*/	5,  				
		/*H_PULSE 	*/	10,  			   
		/*H_BACK 	*/	2,   			   
		/*H_DISP 	*/	WIDTH,    		
		/*V_FRONT	*/	6,   			
		/*V_PULSE	*/	20,			
		/*V_BACK 	*/	3,				
		/*V_DISP 	*/	HEIGHT,  	
		/*H_POL 	*/	0,           
		/*V_PO.   	*/	1				
		)
	file2dvp_v(
		.xclk(pclk), .rst_n(rst_n), .pclk(), .href(), .hsync(),	.vsync(),
		.data(dvp_out_v)
	);
    wire in_href, in_vsync;
    wire [BITS-1:0] in_y, in_u, in_v;
    assign in_href = dvp_href_out;
    assign in_vsync = dvp_vsync_out;
    assign in_y = dvp_out_y[BITS-1:0];
    assign in_u = dvp_out_u[BITS-1:0];
    assign in_v = dvp_out_v[BITS-1:0];
    
    //****************************************************
    //********************** ISP *************************
    //********************** Inputs **********************
    // Module Enables
    reg hist_equ_en, sobel_en, yuv2rgb_en, crop_en, dscale_en, osd_en, yuv444to422_en;
    // Hist Equ
    reg [BITS-1:0] equ_min, equ_max;
    //YUV-RGB
    reg [1:0] in_conv_standard;
    // Crop
    reg [15:0] crop_x, crop_y;
    reg [1:0] irc_output;
    // SCALE
    reg [11:0] s_in_crop_w;
    reg [11:0] s_in_crop_h;
	reg [11:0] s_out_crop_w;
	reg [11:0] s_out_crop_h;
	reg [2:0] dscale_w;
	reg [2:0] dscale_h;
    //YUV
    reg YUV444TO422;
	// OSD
	reg [15:0] osd_x, osd_y, osd_w, osd_h; 
	reg [23:0] osd_color_fg, osd_color_bg ; // 10 bits for each color 
	reg [7:0] alpha;
	// OSD RAM
	reg                          osd_ram_clk;
	reg                          osd_ram_wen;
	reg                          osd_ram_ren;
	reg  [OSD_RAM_ADDR_BITS-1:0] osd_ram_addr;
	wire  [OSD_RAM_DATA_BITS-1:0] osd_ram_wdata;
	 
    // Outputs
    wire  [OSD_RAM_DATA_BITS-1:0] osd_ram_rdata;
    
    wire out_pclk;
    wire out_href;
	wire out_vsync;
	wire [BITS-1:0] out_g;
	wire [BITS-1:0] out_b;
	wire [BITS-1:0] out_r;
	
	//Clock Divider Instantiation
	
	wire scale_clk;
	Clock_divider 
    #(
         SCALE_W
    )
    clk_divider ( pclk, scale_clk);
    
    osd_lut #(OSD_RAM_ADDR_BITS,OSD_RAM_DATA_BITS) lut0(osd_ram_addr, osd_ram_wdata);
	
	// VIP Module Instantiation
	vip_top	#(
	  /*BITS 					*/  BITS,
	  /*WIDTH 					*/  WIDTH,
	  /*HEIGHT 					*/  HEIGHT,
      /*OSD_RAM_ADDR_BITS       */  OSD_RAM_ADDR_BITS,
	  /*OSD_RAM_DATA_BITS       */  OSD_RAM_DATA_BITS,
	  /*USE_HIST_EQU			*/  `USE_HIST_EQU,
	  /*USE_SOBEL				*/	`USE_SOBEL,
	  /*USE_YUV2RGB				*/	`USE_RGBC,	  
	  /*USE_CROP				*/  `USE_IRC,
	  /*USE_DSCALE    			*/  `USE_SCALE,
	  /*USE_OSD					*/	`USE_OSD,					
	  /*USE_YUV444TO422			*/  `USE_YUVConvFormat
	  )
	  vip_top_i0(
		// Clock and rest
		.pclk(dvp_clk_out),
		.scale_pclk(scale_clk), 
		.rst_n(rst_n),
		// Input 
		.in_href( in_href ), .in_vsync(in_vsync), .in_y(in_y), .in_u(in_u), .in_v(in_v),
		// Output
		.out_pclk(out_pclk), .out_href(out_href), .out_vsync(out_vsync), .out_r(out_r), .out_g(out_g), .out_b(out_b), 
		// Module Enables
		.hist_equ_en(hist_equ_en), .sobel_en(sobel_en), .yuv2rgb_en(yuv2rgb_en), .irc_en(crop_en), .dscale_en(dscale_en), .osd_en(osd_en), .yuv444to422_en(yuv444to422_en),
		// Hist_equ
		.equ_min(equ_min), .equ_max(equ_max),
		//YUV-RGB
		.in_conv_standard(in_conv_standard),
		// Crop
		.crop_x(crop_x), .crop_y(crop_y),
		.irc_output(irc_output),
		//scale
		.s_in_crop_w(s_in_crop_w),
		.s_in_crop_h(s_in_crop_h),
		.s_out_crop_w(s_out_crop_w),
		.s_out_crop_h(s_out_crop_h),
		.dscale_w(dscale_w),
		.dscale_h(dscale_h),
		//YUV
		.YUV444TO422(YUV444TO422),
		// OSD 						 
		.osd_x(osd_x), .osd_y(osd_y), .osd_w(osd_w), .osd_h(osd_h),
		.fg_color(osd_color_fg), .bg_color(osd_color_bg), .alpha(alpha),
		.osd_ram_clk(osd_ram_clk), .osd_ram_wen(osd_ram_wen), .osd_ram_ren(osd_ram_ren), .osd_ram_addr(osd_ram_addr), .osd_ram_wdata(osd_ram_wdata), .osd_ram_rdata(osd_ram_rdata)
		);

tb_dvp_to_file
	#(
		/*FILE 		*/ OUT_FILE,
		/*BITS 		*/	BITS_FILE*3  // 3 x BITS  for three channels       
	 )
	dvp2file
	(
		.pclk(out_pclk), 
		.rst_n(rst_n),
		.href(out_href),
		.vsync(out_vsync),
		.data({{8'd0,out_b}, {8'd0,out_g}, {8'd0,out_r}})
	);


initial begin
    // enable signals
    hist_equ_en = HIST_EQU_EN;
    sobel_en = SOBEL_EN;
    yuv2rgb_en = RGBC_EN;
    crop_en =  IRC_EN;
    dscale_en = SCALE_EN;
    osd_en = OSD_EN ;
    yuv444to422_en = YUVConvFormat_EN;
    
    // Parameter values
    // Hist Equ
    equ_min = EQU_MIN;
    equ_max = EQU_MAX;
    //YUV-RGB
    in_conv_standard = IN_CONV_STANDARD;
    // Crop
    crop_x = CROP_X;
    crop_y = CROP_Y;
    irc_output = IRC_OUTPUT;
    
    //Scale
    s_in_crop_w = S_IN_CROP_W;
    s_in_crop_h = S_IN_CROP_H;
    s_out_crop_w = S_OUT_CROP_W;
    s_out_crop_h = S_OUT_CROP_H;
    dscale_w = SCALE_W;
    dscale_h = SCALE_H;
    
    //YUV 
    YUV444TO422 = YUV444TO422_Value;
    // OSD
    osd_ram_clk = 0;
	osd_ram_wen = 0; 
	osd_ram_ren = 0;
	osd_ram_addr = 0;
//	osd_ram_wdata = 0;
    osd_x = OSD_X;
    osd_y = OSD_Y;
    osd_w = OSD_W;
    osd_h = OSD_H;
    osd_color_fg = OSD_COLOR_FG;
    osd_color_bg = OSD_COLOR_BG;
    alpha = ALPHA;
    
	// Reset and clock generation
	rst_n = 0;
	pclk = 0;
	#20
	rst_n = 1;
	end
	
always #2 osd_ram_clk  <= ~osd_ram_clk;
always #4 osd_ram_addr <= osd_ram_wen ? osd_ram_addr + 1'b1 : osd_ram_addr;
initial begin
	#200      osd_ram_wen <= 1;
	#(8*128) osd_ram_wen <= 0;
end

always #10 begin
pclk = ~pclk;
end
endmodule

module osd_lut
#(
	parameter INDEX_BITS = 8,
	parameter DATA_BITS = 32
)
(
	input [INDEX_BITS-1:0] index,
	output [DATA_BITS-1:0] value
);
	reg [DATA_BITS-1:0] v;
	assign value = v;
	
	always @ (*) begin
		case (index)
			0:   v = 32'h0;
			1:   v = 32'h0;
			2:   v = 32'h0;
			3:   v = 32'hc;
			4:   v = 32'h0;
			5:   v = 32'h0;
			6:   v = 32'h0;
			7:   v = 32'h18;
			8:   v = 32'h0;
			9:   v = 32'h1fe;
			10:  v = 32'h0;
			11:  v = 32'h70;
			12:  v = 32'h0;
			13:  v = 32'h3fe;
			14:  v = 32'h0;
			15:  v = 32'he0;
			16:  v = 32'h1f;
			17:  v = 32'hfc0003fe;
			18:  v = 32'h0;
			19:  v = 32'h3c0;
			20:  v = 32'hff;
			21:  v = 32'hfc0007ff;
			22:  v = 32'h0;
			23:  v = 32'h7c0;
			24:  v = 32'h3ff;
			25:  v = 32'hfc003fff;
			26:  v = 32'he0000000;
			27:  v = 32'h1f80;
			28:  v = 32'hfff;
			29:  v = 32'hfc01ffff;
			30:  v = 32'hfc700000;
			31:  v = 32'h3f00;
			32:  v = 32'h7fff;
			33:  v = 32'hf8e7ffff;
			34:  v = 32'hfffc0000;
			35:  v = 32'h7e00;
			36:  v = 32'h1ffff;
			37:  v = 32'hf8fff800;
			38:  v = 32'hfffe0000;
			39:  v = 32'hfc00;
			40:  v = 32'h7ffff;
			41:  v = 32'hf87fc000;
			42:  v = 32'h1fff0000;
			43:  v = 32'h1f800;
			44:  v = 32'h1fffff;
			45:  v = 32'hf8ff0000;
			46:  v = 32'h7ff0000;
			47:  v = 32'h3f800;
			48:  v = 32'h1fffff;
			49:  v = 32'hf87c1fff;
			50:  v = 32'h81fe0000;
			51:  v = 32'h7f000;
			52:  v = 32'h1fffff;
			53:  v = 32'hf0387fff;
			54:  v = 32'he0fe0000;
			55:  v = 32'hfe000;
			56:  v = 32'h1fffff;
			57:  v = 32'hf001ffff;
			58:  v = 32'hf87e0000;
			59:  v = 32'h1fc000;
			60:  v = 32'h3ffcff;
			61:  v = 32'hf007ffff;
			62:  v = 32'hfe3e0000;
			63:  v = 32'h3f8000;
			64:  v = 32'h3fe0ff;
			65:  v = 32'hf00fffff;
			66:  v = 32'hff1f0000;
			67:  v = 32'h3f0000;
			68:  v = 32'h3f81ff;
			69:  v = 32'hf01fffff;
			70:  v = 32'hff9f00f0;
			71:  v = 32'h67e0000;
			72:  v = 32'h3c01ff;
			73:  v = 32'he03fffff;
			74:  v = 32'hff8f87fc;
			75:  v = 32'hcfc0000;
			76:  v = 32'h3001ff;
			77:  v = 32'he07fffff;
			78:  v = 32'hffcf87ff;
			79:  v = 32'hb9fc0000;
			80:  v = 32'h1ff;
			81:  v = 32'he0fffc07;
			82:  v = 32'hffe7c1ff;
			83:  v = 32'hf3f80000;
			84:  v = 32'h1ff;
			85:  v = 32'he1fff001;
			86:  v = 32'hffe7f87f;
			87:  v = 32'hf7f00000;
			88:  v = 32'h1ff;
			89:  v = 32'hc1ffe000;
			90:  v = 32'hffe7fc1f;
			91:  v = 32'he7e00000;
			92:  v = 32'h3ff;
			93:  v = 32'hc3ffc000;
			94:  v = 32'hffe3fc0f;
			95:  v = 32'hcfc00000;
			96:  v = 32'h3ff;
			97:  v = 32'hc3ff8000;
			98:  v = 32'h7fe3fc1f;
			99:  v = 32'h9fc00000;
			100: v = 32'h3ff;
			101: v = 32'hc3ff8000;
			102: v = 32'h7fe3fc3f;
			103: v = 32'h3f800000;
			104: v = 32'h3ff;
			105: v = 32'hc3ff0000;
			106: v = 32'h7fe3fc7e;
			107: v = 32'h7f000000;
			108: v = 32'h3ff;
			109: v = 32'h83ff0000;
			110: v = 32'hffe7fcfc;
			111: v = 32'hfe000000;
			112: v = 32'h7ff;
			113: v = 32'h83ff0000;
			114: v = 32'hffe7f0fd;
			115: v = 32'hfc000000;
			116: v = 32'h7ff;
			117: v = 32'h87ff0000;
			118: v = 32'hffe7c1f9;
			119: v = 32'hfe000000;
			120: v = 32'h7ff;
			121: v = 32'h83ff0001;
			122: v = 32'hffe783f3;
			123: v = 32'hff000000;
			124: v = 32'h7ff;
			125: v = 32'h83ff8003;
			126: v = 32'hffcf87e7;
			127: v = 32'hff000000;
			128: v = 32'hfff;
			129: v = 32'h3ff8007;
			130: v = 32'hffcf0fcf;
			131: v = 32'hff800000;
			132: v = 32'hfff;
			133: v = 32'h3ffe00f;
			134: v = 32'hff9f1f9f;
			135: v = 32'hffc00000;
			136: v = 32'hfff;
			137: v = 32'h1fff87f;
			138: v = 32'hff0e1f3f;
			139: v = 32'hffc00000;
			140: v = 32'hfff;
			141: v = 32'h1ffffff;
			142: v = 32'hff043f71;
			143: v = 32'hffe00000;
			144: v = 32'hfff;
			145: v = 32'hffffff;
			146: v = 32'hfc007e41;
			147: v = 32'hfff00000;
			148: v = 32'h1ffe;
			149: v = 32'h7fffff;
			150: v = 32'hf800fc00;
			151: v = 32'hfff00000;
			152: v = 32'h1ffe;
			153: v = 32'h3fffff;
			154: v = 32'hf001f800;
			155: v = 32'h7ff80000;
			156: v = 32'h1ffe;
			157: v = 32'h1fffff;
			158: v = 32'he003f000;
			159: v = 32'h3ffc0000;
			160: v = 32'h1ffe;
			161: v = 32'hfffff;
			162: v = 32'h8007e000;
			163: v = 32'h3ffe0000;
			164: v = 32'h1ffe;
			165: v = 32'h1fffe;
			166: v = 32'h7c000;
			167: v = 32'h1ffe0000;
			168: v = 32'h0;
			169: v = 32'h1fe0;
			170: v = 32'h0;
			171: v = 32'h0;
			172: v = 32'h0;
			173: v = 32'h0;
			174: v = 32'h0;
			175: v = 32'h0;
			176: v = 32'h0;
			177: v = 32'h0;
			178: v = 32'h0;
			179: v = 32'h0;
			180: v = 32'h0;
			181: v = 32'h0;
			182: v = 32'h0;
			183: v = 32'h0;
			184: v = 32'h1188;
			185: v = 32'h4030042;
			186: v = 32'h1038501;
			187: v = 32'h1c0000;
			188: v = 32'h3f9e;
			189: v = 32'he1fe0e7;
			190: v = 32'h79feff3;
			191: v = 32'hf87f0000;
			192: v = 32'h7f9e;
			193: v = 32'he3ff1ef;
			194: v = 32'h87bfcff7;
			195: v = 32'hfcff0000;
			196: v = 32'h701f;
			197: v = 32'he7879cf;
			198: v = 32'hc7380e07;
			199: v = 32'h3ce20000;
			200: v = 32'h701f;
			201: v = 32'h9ef011cf;
			202: v = 32'hc7381e07;
			203: v = 32'h1ce00000;
			204: v = 32'h7f3f;
			205: v = 32'h9ce001cf;
			206: v = 32'he73f9fc7;
			207: v = 32'h3cf00000;
			208: v = 32'h7f39;
			209: v = 32'hdde1f9ce;
			210: v = 32'he73f9fe7;
			211: v = 32'hfc7c0000;
			212: v = 32'h7f39;
			213: v = 32'hdde1f9ce;
			214: v = 32'h7f3f9fc7;
			215: v = 32'hf83e0000;
			216: v = 32'hf038;
			217: v = 32'hfce1fbde;
			218: v = 32'h7e781c0f;
			219: v = 32'he00f0000;
			220: v = 32'he038;
			221: v = 32'hfcf07b9e;
			222: v = 32'h3e703c0e;
			223: v = 32'hf0070000;
			224: v = 32'hfe78;
			225: v = 32'h7c7ff39c;
			226: v = 32'h3e7f3f8e;
			227: v = 32'h71ff0000;
			228: v = 32'hff70;
			229: v = 32'h787fe39c;
			230: v = 32'h1e7fbfce;
			231: v = 32'h39fe0000;
			232: v = 32'hfe70;
			233: v = 32'h381f839c;
			234: v = 32'hc7f3fce;
			235: v = 32'h38f80000;
			236: v = 32'h0;
			237: v = 32'h0;
			238: v = 32'h0;
			239: v = 32'h0;
			240: v = 32'h0;
			241: v = 32'h0;
			242: v = 32'h0;
			243: v = 32'h0;
			244: v = 32'h0;
			245: v = 32'h0;
			246: v = 32'h0;
			247: v = 32'h0;
			248: v = 32'h0;
			249: v = 32'h0;
			250: v = 32'h00000000;
			251: v = 32'h00000000;
			252: v = 32'h00000000;
			253: v = 32'h00000000;
			254: v = 32'h00000000;
			255: v = 32'h00000000;
			default: v = 32'h00000000;
		endcase
	end
endmodule