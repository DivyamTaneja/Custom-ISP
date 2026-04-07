create_clock -period 8.000 -name pclk -waveform {0.000 4.000} [get_ports pclk]
create_generated_clock -name isp_top_i0/_AWB.isp_awb_i0/clk_slow_reg_0 -source [get_ports pclk] -divide_by 8 [get_pins isp_top_i0/_AWB.isp_awb_i0/clk_slow_reg/Q]

# Uncomment any ONE of the following two constraints
set_operating_conditions -process maximum
#set_operating_conditions -process typical

# Uncomment any ONE of the following three constraints
#set_operating_conditions -voltage {vccint 0.698}
#set_operating_conditions -voltage {vccint 0.720}
set_operating_conditions -voltage {vccint 0.742}

# Uncomment any ONE of the following three constraints
set_operating_conditions -junction_temp 85.0
#set_operating_conditions -junction_temp 0.0
#set_operating_conditions -junction_temp auto