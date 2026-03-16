#!/bin/python3
# -*- coding: UTF-8 -*-

import time
import datetime
import string_to_seven_segment_display as display_class

latch_pin = 11
clock_pin = 13
data_pin = 12
reverse_strings = False

if __name__ == "__main__":
	display = display_class.string_to_seven_segment_display(latch_pin, clock_pin, data_pin, reverse_strings)
	did_run = False
	while True:
		now = datetime.datetime.now()
		if now.microsecond > 950000:
			if did_run == False:
				now += datetime.timedelta(0,1)
				int_second = int(now.strftime("%S"))
				if (int_second % 2) == 0:
					time_string = now.strftime("%H.%M.%S")
				else:
					time_string = now.strftime("%H%M%S")
				display.string_to_segments(time_string, True)
				did_run = True
		else:
			did_run = False
		time.sleep(0.02)

