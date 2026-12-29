# Requires the Qref/OpenSTA deep_pins helper.
# Note: This only works for the post-layout netlists of MPW1109!!!
# Only enable the timing paths in tile[2][2]
set wire_len 16
set start_x 0
set end_x [expr 1 + ${start_x} + ${wire_len}]
for {set ix ${start_x}} {$ix < ${end_x} } {incr ix} {
    set pins [deep_pins "fpga_core_inst/*tile_${ix}__4_/sb*/chanx_left_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
    set pins [deep_pins "fpga_core_inst/*tile_${ix}__4_/sb*/chanx_right_*"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
    set pins [deep_pins "fpga_core_inst/*tile_${ix}__4_/cbx*/chan*_in"]
    if {[llength $pins] > 0} {
        unset_disable_timing $pins
    }
}
