# Generic R2G v6 OpenSTA export.  Required paths are supplied by environment
# variables so the same script can process every design family.

foreach variable {
    R2G_TECH_LEF R2G_CELL_LEF R2G_LIBERTY R2G_ROUTE_DEF
    R2G_SDC R2G_SPEF R2G_REPORT_DIR
} {
    if {![info exists ::env($variable)]} {
        error "Missing environment variable $variable"
    }
}

set report_dir [file normalize $::env(R2G_REPORT_DIR)]
file mkdir $report_dir

foreach required_file [list \
    $::env(R2G_TECH_LEF) $::env(R2G_CELL_LEF) $::env(R2G_LIBERTY) \
    $::env(R2G_ROUTE_DEF) $::env(R2G_SDC) $::env(R2G_SPEF)] {
    if {![file isfile $required_file]} {
        error "Missing required input: $required_file"
    }
}

set standalone [expr {[info exists ::env(R2G_ROUTE_VERILOG)] && $::env(R2G_ROUTE_VERILOG) ne ""}]
if {!$standalone} {
    read_lef $::env(R2G_TECH_LEF)
    read_lef $::env(R2G_CELL_LEF)
    if {[info exists ::env(R2G_EXTRA_LEFS)] && $::env(R2G_EXTRA_LEFS) ne ""} {
        foreach extra_lef [split $::env(R2G_EXTRA_LEFS) "|"] {
            read_lef $extra_lef
        }
    }
}
read_liberty $::env(R2G_LIBERTY)
if {[info exists ::env(R2G_EXTRA_LIBERTIES)] && $::env(R2G_EXTRA_LIBERTIES) ne ""} {
    foreach extra_liberty [split $::env(R2G_EXTRA_LIBERTIES) "|"] {
        read_liberty $extra_liberty
    }
}
if {$standalone} {
    read_verilog $::env(R2G_ROUTE_VERILOG)
    link_design $::env(R2G_TOP_MODULE)
} else {
    read_def $::env(R2G_ROUTE_DEF)
}
read_sdc $::env(R2G_SDC)
read_spef $::env(R2G_SPEF)

set sta_report_default_digits 9
report_checks -path_delay max -group_count 1 -endpoint_count 1 -format end > /dev/null

set group_budget 1000000
set endpoint_paths 1
set report_fields {slew capacitance input_pin net fanout}

foreach {filename delay_type} {
    paths_late_rise.rpt   max_rise
    paths_late_fall.rpt   max_fall
    paths_early_rise.rpt  min_rise
    paths_early_fall.rpt  min_fall
} {
    report_checks \
        -path_delay $delay_type \
        -group_count $group_budget \
        -endpoint_count $endpoint_paths \
        -sort_by_slack \
        -format full_clock_expanded \
        -fields $report_fields \
        -digits 9 \
        -no_line_splits \
        > [file join $report_dir $filename]
}

# Compatibility reports still feed the original pin/io_pin six-column labels.
report_checks \
    -path_delay max \
    -group_count $group_budget \
    -endpoint_count $endpoint_paths \
    -sort_by_slack \
    -format full_clock_expanded \
    -fields $report_fields \
    -digits 9 \
    -no_line_splits \
    > [file join $report_dir paths_max.rpt]

report_checks \
    -path_delay min \
    -group_count $group_budget \
    -endpoint_count $endpoint_paths \
    -sort_by_slack \
    -format full_clock_expanded \
    -fields $report_fields \
    -digits 9 \
    -no_line_splits \
    > [file join $report_dir paths_min.rpt]

write_sdf -include_typ -digits 9 [file join $report_dir timing.sdf]
report_check_types -format end -digits 9 > [file join $report_dir timing_summary.rpt]

# stdout is redirected to pin_timing.rpt by the Python runner.  Loading the
# design only once is materially faster than separate main and pin processes.
foreach pin [get_pins -hierarchical *] {
    set object_name [get_full_name $pin]
    puts "@@PIN_BEGIN $object_name"
    puts "@@ARRIVAL"
    if {[catch {report_arrival $pin} message]} { puts "@@ARRIVAL_ERROR $message" }
    puts "@@REQUIRED"
    if {[catch {report_required $pin} message]} { puts "@@REQUIRED_ERROR $message" }
    puts "@@SLACK"
    if {[catch {report_slack $pin} message]} { puts "@@SLACK_ERROR $message" }
    puts "@@SLEW"
    if {[catch {report_slews $pin} message]} { puts "@@SLEW_ERROR $message" }
    puts "@@PIN_END $object_name"
}

foreach port [get_ports *] {
    set object_name [get_full_name $port]
    puts "@@PORT_BEGIN $object_name"
    puts "@@ARRIVAL"
    if {[catch {report_arrival $port} message]} { puts "@@ARRIVAL_ERROR $message" }
    puts "@@REQUIRED"
    if {[catch {report_required $port} message]} { puts "@@REQUIRED_ERROR $message" }
    puts "@@SLACK"
    if {[catch {report_slack $port} message]} { puts "@@SLACK_ERROR $message" }
    puts "@@SLEW"
    if {[catch {report_slews $port} message]} { puts "@@SLEW_ERROR $message" }
    puts "@@PORT_END $object_name"
}

puts "@@R2G_PIN_EXPORT_COMPLETE"
