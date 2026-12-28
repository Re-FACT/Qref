# Virtual clock: 100 MHz
create_clock -name virtual_clock -period 10

# Maximum delay constraints
set ibuf_ports [get_ports -quiet "*ibuf*"]
set obuf_ports [get_ports -quiet "*obuf*"]

if {[llength $ibuf_ports]} {
    set_max_delay -from $ibuf_ports 0
}

if {[llength $obuf_ports]} {
    set_max_delay -to $obuf_ports 0
}
