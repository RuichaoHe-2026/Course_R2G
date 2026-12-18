###############################################################################
# Created by write_sdc
###############################################################################
current_design RCFilter
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name core_clk -period 0.276999980211 [get_ports {clk}]
set_clock_uncertainty -setup 0.013849999756 core_clk
set_clock_uncertainty -hold 0.020000001416 core_clk
set_input_delay 0.041549999267 -clock [get_clocks {core_clk}] -add_delay [get_ports {bitIn}]
set_input_delay 0.041549999267 -clock [get_clocks {core_clk}] -add_delay [get_ports {en}]
set_input_delay 0.041549999267 -clock [get_clocks {core_clk}] -add_delay [get_ports {rst}]
set_output_delay 0.041549999267 -clock [get_clocks {core_clk}] -add_delay [get_ports {bitOut}]
###############################################################################
# Environment
###############################################################################
###############################################################################
# Design Rules
###############################################################################
