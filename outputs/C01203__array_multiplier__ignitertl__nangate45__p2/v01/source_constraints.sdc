###############################################################################
# Created by write_sdc
###############################################################################
current_design array_multiplier
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name virtual_clk -period 0.998000025749 
set_clock_uncertainty -setup 0.049899999052 virtual_clk
set_clock_uncertainty -hold 0.020000001416 virtual_clk
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[0]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[1]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[2]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[3]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[4]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[5]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[6]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {a[7]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[0]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[1]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[2]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[3]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[4]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[5]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[6]}]
set_input_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {b[7]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[0]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[10]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[11]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[12]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[13]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[14]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[15]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[1]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[2]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[3]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[4]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[5]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[6]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[7]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[8]}]
set_output_delay 0.149700000882 -clock [get_clocks {virtual_clk}] -add_delay [get_ports {product[9]}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
