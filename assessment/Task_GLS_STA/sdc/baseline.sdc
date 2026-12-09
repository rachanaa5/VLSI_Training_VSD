set_units -time ns
create_clock -name clk -period 10.00 [get_pins pll/CLK]
set_clock_uncertainty -setup 0.30 [get_clocks clk]
set_clock_uncertainty -hold 0.03 [get_clocks clk]
