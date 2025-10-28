import RPi.GPIO as gpio
import time
import random
from datetime import datetime
from math import trunc

out_pin = 5
gpio.setmode(gpio.BOARD)
gpio.setup(out_pin, gpio.OUT)


"""
Function to drive the numuber of fixed width pulses
"""

def drive_clicks(clicks, t):
    clicks = int(clicks)
    if clicks==0:
        click_width = 0
    else:
        click_width = t/clicks
    now = datetime.now()
    print (f"Driving {clicks} clicks at {now}")
    for i in range(clicks):
        gpio.output(out_pin, gpio.HIGH)
        gpio.output(out_pin, gpio.LOW)
        time.sleep(click_width)
    return


"""
flow rate to number of clicks
rate is in gallons/minute
t is time in minutes
round down
"""

def flow_2_n(rate, t):
    clicks = rate*t/60
    return (trunc(clicks))


### Now lets create some test data

## turn on faucet to wash my face
drive_clicks(flow_2_n(2.4, 60), 60)
time.sleep(10)

drive_clicks(flow_2_n(2.0, 30), 30)

#gpio.cleanup()
