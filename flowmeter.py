
import RPi.GPIO as gpio
import time
from datetime import datetime
import random

global clicks
in_pin = 3
channel = 3

gpio.setmode(gpio.BOARD)
gpio.setup(in_pin, gpio.IN, pull_up_down=gpio.PUD_DOWN)

def my_callback(channel):
    print(f"Click detected at {datetime.now()}")

gpio.add_event_detect(channel, gpio.RISING, callback=my_callback)

while True:
    pass

