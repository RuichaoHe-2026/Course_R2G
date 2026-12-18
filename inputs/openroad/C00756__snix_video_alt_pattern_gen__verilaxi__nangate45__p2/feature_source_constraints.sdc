###############################################################################
# Created by write_sdc
###############################################################################
current_design snix_video_alt_pattern_gen
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name virtual_clk -period 0.754999995232 
set_clock_uncertainty -setup 0.037749998271 virtual_clk
set_clock_uncertainty -hold 0.020000001416 virtual_clk
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {active_video}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {frame_sel}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[0]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[1]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[2]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[3]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[4]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[5]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[6]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[7]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[8]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_x[9]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[0]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[1]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[2]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[3]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[4]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[5]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[6]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[7]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[8]}]
set_input_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_y[9]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[0]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[10]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[11]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[12]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[13]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[14]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[15]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[16]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[17]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[18]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[19]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[1]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[20]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[21]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[22]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[23]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[2]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[3]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[4]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[5]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[6]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[7]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[8]}]
set_output_delay 0.113250002265 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {pixel_data[9]}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
