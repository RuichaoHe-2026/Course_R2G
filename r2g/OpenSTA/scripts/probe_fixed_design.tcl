read_liberty $::env(R2G_LIBERTY)
foreach lib [split $::env(R2G_EXTRA_LIBERTIES) "|"] {if {$lib ne ""} {read_liberty $lib}}
read_verilog $::env(R2G_ROUTE_VERILOG)
link_design $::env(R2G_TOP_MODULE)
read_sdc $::env(R2G_SDC)
read_spef $::env(R2G_SPEF)
set sta_report_default_digits 12
foreach name [split $::env(R2G_PROBE_PINS) "|"] {
    set pin [sta::find_pin $name]
    if {$pin eq "NULL"} {error "Missing requested probe pin: $name"}
    puts "@@PIN_BEGIN $name"
    report_slews $pin
    puts "@@PIN_END $name"
}
puts "@@FIXED_PROBE_COMPLETE"
