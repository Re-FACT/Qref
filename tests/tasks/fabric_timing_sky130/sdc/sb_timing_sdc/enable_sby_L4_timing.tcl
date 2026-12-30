# Requires the Qref/OpenSTA deep_pins helper.
# Note: This only works for the post-layout netlists of MPW1109!!!
# Only enable the timing paths in tile[2][2]

set wire_len 4
set start_y 2
set end_y [expr {1 + $start_y + $wire_len}]

for {set iy $start_y} {$iy < $end_y} {incr iy} {

    # Enable timing through switch block outputs
    set pattern [format \
        {fpga_core_inst/*tile_1__%d_/sb*/chany_top_out*} $iy]

    set pins [inner_leaf_pins [deep_pins $pattern]]

    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }

    # Enable timing through connection block inputs
    set pattern [format \
        {fpga_core_inst/*tile_1__%d_/cby*/chany_bottom_in*} $iy]

    set pins [inner_leaf_pins [deep_pins $pattern]]

    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
}
