create_clock -name CLK_0 -period 10 -waveform {0 5} [get_ports "clk[0]"]
create_clock -name CLK_1 -period 10 -waveform {0 5} [get_ports "clk[1]"]
