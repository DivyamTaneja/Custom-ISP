/*************************************************************************
> File Name: tb_shift_div.v
> Description: Test bench for shift divider
> Author: 10xEngineers
> Mail: isp@10xengineers.ai
************************************************************************/
`timescale 1ns / 1ps


module tb_shift_div;
localparam BITS = 48;

reg clk;
reg rst_n;
reg enable;
reg [BITS-1:0] a; 
reg [BITS-1:0] b;

wire [BITS-1:0] c;
wire [BITS-1:0] d;
wire done;

shift_div #(BITS) shift_div_i0 (clk, rst_n, enable , a, b, c , d, done);  

// Number of inputs for which output is to be tested
localparam NoOfInputs = 11;
reg [BITS-1:0] dividend[NoOfInputs-1:0];
reg [BITS-1:0] divisor[NoOfInputs-1:0];
reg [BITS-1:0] quotient[NoOfInputs-1:0];
reg [BITS-1:0] remainder[NoOfInputs-1:0];

  reg [63:0] number1;
  reg [63:0] number2;
  integer file;
  integer result;
  integer i;  
  
  initial begin
    i = 0;
    file = $fopen("test_vector.txt", "r"); // Open the file for reading
    if (file == 0) begin
      $display("Error opening file");
      $finish;
    end
    while (!$feof(file)) begin
      result = $fscanf(file, "%d %d", number1, number2); // Read two numbers separated by a space
      if (result == 2) begin
        dividend[i] = number1;
        divisor[i] = number2;
        i = i + 1;
      end else begin
        $display("Error reading numbers from file");
      end
    end
    $fclose(file); // Close the file
    end




initial begin
clk = 0;
rst_n = 0;
#20 
rst_n = 1;
end 

reg [11:0] count;
always @ (posedge done or negedge rst_n ) begin
if (!rst_n) begin
    count <= 0;
    a <= 0;
    b <= 1;
    enable <= 1;
    end 
else if (count < NoOfInputs) begin // giving a new input to the divider when done
    count <= count + 1;
    a <= dividend[count];
    b <= divisor[count];
    quotient[count] <= c;
    remainder[count] <= d;
    end
else begin
    count <= 0;
    end 
end

// counter for dumping logic
reg [11:0] clk_counter;
always @ (posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        clk_counter <= 0;
        end
    else if (clk_counter < (NoOfInputs+1)*(BITS*2+4)) begin
        clk_counter <= clk_counter + 1;
        end
    else begin
        clk_counter <= 0;
        end
end
    
    
// dumping logic
wire [63:0] _quotient, _dividend, _divisor,_remiander;
reg dump0;
assign _dividend = {32'd0,a};
assign _divisor = {32'd0,b};	
assign _quotient = {32'd0,c};
assign _remiander = {32'd0,d};
integer fd1, c1, fd2, c2, fd3, c3, fd4,c4;
	always @(posedge clk or negedge rst_n) begin
		if (!rst_n) begin
			fd1 = $fopen("fsm_dividend.bin", "wb");
			fd2 = $fopen("fsm_divisor.bin", "wb");
			fd3 = $fopen("fsm_quotient.bin", "wb");
			fd4 = $fopen("fsm_remainder.bin", "wb");
			dump0 <= 1;
			end
		else if (clk_counter < ((NoOfInputs+1)*(BITS*2+4)  ) && dump0 == 1 && done == 1) begin
			for (c1 = 0; c1 < 64/8; c1 = c1 + 1)
				$fwrite(fd1, "%c", _dividend[(c1*8)+:8]);
			for (c2 = 0; c2 < 64/8; c2 = c2 + 1)
				$fwrite(fd2, "%c", _divisor[(c2*8)+:8]);
			for (c3 = 0; c3 < 64/8; c3 = c3 + 1)
				$fwrite(fd3, "%c", _quotient[(c3*8)+:8]);
			for (c4 = 0; c4 < 64/8; c4 = c4 + 1)
				$fwrite(fd4, "%c", _remiander[(c4*8)+:8]);
			end
		else if (dump0 == 1 && clk_counter == ((NoOfInputs+1)*(BITS*2+4)) && done == 1) begin
		         dump0 <= 0;
			     $fflush(fd1);
			     $fclose(fd1);
			     $fflush(fd2);
			     $fclose(fd2);
			     $fflush(fd3);
			     $fclose(fd3);
			     $fflush(fd4);
			     $fclose(fd4);
			     end
			 else begin
			     dump0 <= dump0;
			 end
						
	end



always 
#10 clk = ~clk;

endmodule
