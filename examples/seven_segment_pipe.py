#!/bin/python3
# -*- coding: UTF-8 -*-

import sys
import string_to_seven_segment_display as display_class

latch_pin = 11
clock_pin = 13
data_pin = 12
reverse_strings = False

if __name__ == "__main__":
	display = display_class.string_to_seven_segment_display(latch_pin, clock_pin, data_pin, reverse_strings)
	for line in sys.stdin:
		display.string_to_segments(line, True)

