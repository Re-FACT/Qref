# Requires the Qref/OpenSTA deep_pins helper.
# Note: This only works for the post-layout netlists of MPW1109!!!
# Only enable the timing paths in tile[2][2]
set wire_len 1
set start_y 3
set end_y [expr 1 + ${start_y} + ${wire_len}]
for {set iy ${start_y}} {$iy < ${end_y} } {incr iy} {
    set pins [deep_pins "fpga_core_inst/*tile_1__${iy}_/sb*/chany_top_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
    set pins [deep_pins "fpga_core_inst/*tile_1__${iy}_/sb*/chany_bottom_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
    set pins [deep_pins "fpga_core_inst/*tile_1__${iy}_/sb*/chanx_right_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
    set pins [deep_pins "fpga_core_inst/*tile_1__${iy}_/sb*/chanx_left_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
}
