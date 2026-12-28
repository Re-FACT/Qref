set_max_delay -from "*ibuf*" 0
set_max_delay -to "*obuf*" 0
# clock constraints [ns]
create_clock -name virtual_clock -period 10
