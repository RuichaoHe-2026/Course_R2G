# Resolve source constraints on the SYNTHESIS netlist only. No DEF, Route ODB,
# SPEF, timing reports, or timing labels are read by this script.
if {[catch {
    foreach lib [split $::env(R2G_SOURCE_LIBS) "|"] {read_liberty $lib}
    read_verilog $::env(R2G_SOURCE_NETLIST)
    link_design $::env(R2G_TOP_MODULE)
    read_sdc $::env(R2G_SOURCE_SDC)
    write_sdc -no_timestamp -digits 12 $::env(R2G_RESOLVED_SDC)
    puts "@@R2G_SOURCE_SDC_COMPLETE"
} message]} {
    puts stderr "R2G_SOURCE_SDC_FAILED: $message"
    exit 1
}
