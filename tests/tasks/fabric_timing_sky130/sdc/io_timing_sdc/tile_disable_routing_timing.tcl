# Disable switch block outputs
set sb_pins [deep_pins {sb*/chan*_out[*]}]

if {[llength $sb_pins] > 0} {
    set_disable_timing $sb_pins
}

# Disable connection block inputs
set cb_pins [deep_pins {cb*/chan*_in[*]}]

if {[llength $cb_pins] > 0} {
    set_disable_timing $cb_pins
}
