# -*- coding: UTF-8 -*-

import RPi.GPIO as GPIO
import time

class string_to_seven_segment_display:
	def __init__(self, latch_pin, clock_pin, data_pin, reverse_strings=False):
		self.latch_pin = latch_pin
		self.clock_pin = clock_pin
		self.data_pin = data_pin
		self.reverse_strings = reverse_strings

		self.clock_pause = 0.00001
		self.dot_char = ['.', ',']

		GPIO.setmode(GPIO.BOARD)
		GPIO.setwarnings(False)
		GPIO.setup(self.latch_pin, GPIO.OUT)
		GPIO.setup(self.clock_pin, GPIO.OUT)
		GPIO.setup(self.data_pin, GPIO.OUT)


	def get_segment_code(self, segment):
		# Segments:
		#    _____
		#  _|__A__|_
		# | |     | |
		# |F|     |B|
		# |_|_____|_|
		#  _|__G__|_
		# | |     | |
		# |E|     |C|
		# |_|_____|_|  _
		#   |__D__|   |P|

		segment_code = 0
		segment = segment.upper()

		switch = {
			'A': 0x01, # 00000001
			'B': 0x02, # 00000010
			'C': 0x04, # 00000100
			'D': 0x08, # 00001000
			'E': 0x10, # 00010000
			'F': 0x20, # 00100000
			'G': 0x40, # 01000000
			'P': 0x80, # 10000000
		}

		return switch.get(segment, segment_code)


	def get_char_code(self, in_char):
		char_code = 0x08 # _
		in_char = in_char.upper()

		switch = {
			# 7 segment character hex codes
			# =-_°"'[]
			' ': 0x00,
			'=': 0x48,
			'-': 0x40,
			'_': 0x08,

			# ° = ASCII 176
			'°': 0x63,
			'"': 0x22,

			# ' = ASCII 39
			'\'': 0x20,
			'[': 0x39,
			'(': 0x39,
			'{': 0x39,
			']': 0x0F,
			')': 0x0F,
			'}': 0x0F,

			'/': 0x52,
			'\\': 0x64,
			'<': 0x58,
			'>': 0x4C,
			'^': 0x23,
			'.': 0x80,
			',': 0x80,
			':': 0x84,
			';': 0x84,
			'|': 0x10,
			'!': 0x82,
			'?': 0xD3,

			# numbers
			'0': 0x3F,
			'1': 0x06,
			'2': 0x5B,
			'3': 0x4F,
			'4': 0x66,
			'5': 0x6D,
			'6': 0x7D,
			'7': 0x07,
			'8': 0x7F,
			'9': 0x6F,
			'A': 0x77,
			'@': 0x77,
			'B': 0x7C,
			'C': 0x39,
			'D': 0x5E,
			'E': 0x79,
			'F': 0x71,

			# some more letters
			'G': 0x3D,
			'H': 0x74,
			'I': 0x30,
			'J': 0x1E,
			'K': 0x70,
			'L': 0x38,
			'M': 0x37,
			'N': 0x54,
			'O': 0x5C,
			'P': 0x73,
			'Q': 0x6F,
			'R': 0x50,
			'S': 0x6D,
			'T': 0x78,
			'U': 0x3E,
			'V': 0x1C,
			'W': 0x3E,
			'X': 0x76,
			'Y': 0x6E,
			'Z': 0x5B,
		}
		return switch.get(in_char, char_code)


	def shift_out(self, output_byte):
		binary_string = "{:08b}".format(output_byte)
		for i in range(8):
			GPIO.output(self.data_pin, int(binary_string[i]))
			GPIO.output(self.clock_pin, 1)
			time.sleep(self.clock_pause)
			GPIO.output(self.clock_pin, 0)
			time.sleep(self.clock_pause)


	def string_to_segments(self, input_string, auto_latch):
		if auto_latch:
			# ground latch_pin and hold low for as long as transmitting
			GPIO.output(self.latch_pin, 0)

		current_position = 0
		current_char = 'X'
		next_char = 'X'
		output_byte = 0x00
		input_string = input_string.upper()

		if self.reverse_strings:
			input_string = input_string[::-1]

		while current_position < len(input_string): # length starts with 1
			current_char = input_string[current_position]
			output_byte = self.get_char_code(current_char)

			# if next char is a dot add it to current char and current_position++
			# if current char is a dot do not add next dot
			# if loop is at last char from string do nothing
			#                                   this starts with 0 and length starts with 1
			if current_char not in self.dot_char and current_position < (len(input_string) - 1) and not self.reverse_strings:
				# 4.2.
				# |+|+
				next_char = input_string[current_position + 1]
				if next_char in self.dot_char:
					output_byte = output_byte + self.get_char_code('.')
					current_position += 1

			# reverse logic
			if current_char in self.dot_char and current_position < (len(input_string) - 1) and self.reverse_strings:
				# .2.4
				# |+|+
				next_char = input_string[current_position + 1]
				if next_char not in self.dot_char:
					output_byte = output_byte + self.get_char_code(next_char)
					current_position += 1

			self.shift_out(output_byte)

			current_position += 1

		if auto_latch:
			# return the latch pin high to signal chip that it
			# no longer needs to listen for information
			GPIO.output(self.latch_pin, 1)

