# Convert the exact Route DEF connectivity to gate-level Verilog for standalone
# fixed OpenSTA. No synthesis, placement, buffering or routing is performed.
foreach path [split $::env(R2G_ALL_LEFS) "|"] {read_lef $path}
read_def $::env(R2G_ROUTE_DEF)
write_verilog $::env(R2G_ROUTE_VERILOG)
puts "@@R2G_ROUTE_NETLIST_COMPLETE"
