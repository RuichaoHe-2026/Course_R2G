# Regression fixture: same raw libraries, no threshold edits or SPEF.
read_liberty $::env(R2G_TEST_STD_LIB)
read_liberty $::env(R2G_TEST_RAM_LIB)
read_verilog $::env(R2G_TEST_VERILOG)
link_design slew_minimal
create_clock -period 10 [get_ports clk]
set_input_delay 0.1 -clock clk [get_ports din]
set_input_transition 0.03 [get_ports {din clk}]
set sta_report_default_digits 12
puts "@@REGRESSION_DRIVER"
report_slews [sta::find_pin driver/Z]
for {set bit 0} {$bit < 64} {incr bit} {
    set name [format {mem/w_mask_in[%d]} $bit]
    puts "@@REGRESSION_SINK $bit"
    report_slews [sta::find_pin $name]
}
puts "@@REGRESSION_COMPLETE"
