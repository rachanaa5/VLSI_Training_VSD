set libroot $::env(HOME)/open-pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib

read_liberty $libroot/sky130_fd_sc_hd__ss_100C_1v60.lib
read_verilog output/sta/vsdbabysoc_sta.v
link_design vsdbabysoc

read_sdc assessment/GLS_STA/sdc/modified.sdc

puts "\n===== SETUP PATH ====="
report_checks -path_delay max -format full_clock_expanded -fields {slew capacitance input_pin fanout} -digits 4 -no_line_splits

puts "\n===== HOLD PATH ====="
report_checks -path_delay min -format full_clock_expanded -fields {slew capacitance input_pin fanout} -digits 4 -no_line_splits

puts "\n===== WORST SLACK ====="
report_worst_slack
puts "\n===== WNS ====="
report_wns
puts "\n===== TNS ====="
report_tns
