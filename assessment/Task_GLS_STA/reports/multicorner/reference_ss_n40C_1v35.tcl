set libroot $::env(HOME)/open-pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib

read_liberty /home/lenovo/open-pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_n40C_1v35.lib
read_verilog output/sta/vsdbabysoc_sta.v
link_design vsdbabysoc

read_sdc assessment/GLS_STA/sdc/reference.sdc

puts "\n===== SETUP PATH ====="
report_checks -path_delay max -format full_clock_expanded -digits 4

puts "\n===== HOLD PATH ====="
report_checks -path_delay min -format full_clock_expanded -digits 4

puts "\n===== WORST SLACK ====="
report_worst_slack
puts "\n===== WNS ====="
report_wns
puts "\n===== TNS ====="
report_tns
