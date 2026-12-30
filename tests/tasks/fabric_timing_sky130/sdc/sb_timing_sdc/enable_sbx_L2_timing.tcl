# Requires the Qref/OpenSTA deep_pins helper.
# Note: This only works for the post-layout netlists of MPW1109!!!
# Only enable the timing paths in tile[2][2]

set wire_len 2
set start_x 1
set end_x [expr {1 + $start_x + $wire_len}]

for {set ix $start_x} {$ix < $end_x} {incr ix} {

    # Enable timing through switch block outputs
    set pattern [format \
        {fpga_core_inst/*tile_%d__1_/sb*/chanx_right_out*[*]} $ix]

    set pins [inner_leaf_pins [deep_pins $pattern]]

    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }

    # Enable timing through connection block inputs
    set pattern [format \
        {fpga_core_inst/*tile_%d__1_/cbx*/chanx_left_in*[*]} $ix]

    set pins [inner_leaf_pins [deep_pins $pattern]]

    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
}
