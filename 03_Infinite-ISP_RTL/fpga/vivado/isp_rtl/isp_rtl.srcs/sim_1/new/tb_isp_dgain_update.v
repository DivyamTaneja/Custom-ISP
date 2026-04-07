/*************************************************************************
> File Name: tb_isp_dgain_update.v
> Description: Test bench for digital gain update logic
> Author: 10xEngineers
> Mail: isp@10xengineers.ai
************************************************************************/
`timescale 1ns / 1ps

module tb_isp_dgain_update;

localparam DGAIN_ARRAY_SIZE = 100;
localparam DGAIN_ARRAY_BITS = $clog2(DGAIN_ARRAY_SIZE);

// inputs
reg pclk;
reg rst_n;
reg [1:0] ae_response;

// outputs	
wire [DGAIN_ARRAY_BITS-1:0] dgain_index;

// DUT instanstiation
isp_dgain_update #(DGAIN_ARRAY_SIZE, DGAIN_ARRAY_BITS) isp_dgain_update_i0(pclk, rst_n, ae_response, dgain_index);

// Number of inputs for which output is to be tested
localparam NoOfInputs = 47;
reg [1:0] ae_response_vector[NoOfInputs-1:0];

// Reading the file using it as an input
initial begin
  $readmemb("ae_response_vector.txt", ae_response_vector);    
  end

// Giving input to the module on each clockedge 
reg[7:0] counter; 
always @ (posedge pclk) begin
if (rst_n == 0) begin
    counter <= 0;
    end 
else begin
    if (counter < NoOfInputs)
        counter <= counter +1;
    else 
        counter <= 0;
end  
end

always @(*)  
ae_response = ae_response_vector[counter];

// dumping the index updates
wire [15:0] _dg_index_out;
reg dump0;
assign _dg_index_out = {14'd0,dgain_index};	//reg reset value = 0 from inside 'isp_dgain_update'
integer fd, c;
	always @(posedge pclk or negedge rst_n) begin
		if (!rst_n) begin
			fd = $fopen("ae_feedback.bin", "wb");
			dump0 <= 1;
			end
		else if (counter <NoOfInputs && dump0 == 1)
			for (c = 0; c < 16/8; c = c + 1)
				$fwrite(fd, "%c", _dg_index_out[(c*8)+:8]);
		else if (dump0 == 1) begin
		         dump0 <= 0;
			     $fflush(fd);
			     $fclose(fd);
			     end
			 else begin
			     dump0 <= dump0;
			 end
						
	end

reg [15:0] _prev_ae_response;
reg dump1;
always @(*)
_prev_ae_response = {14'd0,ae_response_vector[counter-1]};

integer fd1,c2;
	always @(posedge pclk or negedge rst_n) begin
		if (!rst_n) begin
			fd1 = $fopen("ae_response_input.bin", "wb");
			dump1 <= 1;
			end
		else if (counter <NoOfInputs && dump1 == 1)
			for (c2 = 0; c2 < 16/8; c2 = c2 + 1)
				$fwrite(fd1, "%c", _prev_ae_response[(c2*8)+:8]);
		else if (dump1 == 1) begin
		    dump1 <= 0;
			$fflush(fd1);
			$fclose(fd1);
			end
			else begin
			dump1 <= dump1;
			end 			
	end

initial begin
	// clock and reset
	rst_n = 0;
	pclk = 0; 
	#20
	rst_n = 1;
end

always #10 begin
pclk = ~pclk;
end
endmodule