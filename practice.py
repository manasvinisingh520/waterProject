import RPi.GPIO as gpio
import time
import random
from datetime import datetime

out_pin = 5
gpio.setmode(gpio.BOARD)
gpio.setup(out_pin, gpio.OUT)


"""
Function to drive the numuber of fixed width pulses
"""

def drive_pulse(n, t):
    pulse_width = t/n
    now = datetime.now()
    print (f"Driving {n} pulses at {now}")
    for i in range(n):
        gpio.output(out_pin, gpio.HIGH)
        time.sleep(pulse_width/2)
        gpio.output(out_pin, gpio.LOW)
        time.sleep(pulse_width/2)
    return


"""
flow rate to number of pulses mapping
rate is in gallons/minute
t is time in seconds.
return int n
"""

def flow_2_n(rate, t):
    v = rate * t/60
    return int(500*v)


### Now lets create some test data

## turn on faucet to wash my face
drive_pulse(flow_2_n(0.4, 30), 30)

#time.sleep(10)

## flush
#drive_pulse(flow_2_n(1.0, 60), 60)

#time.sleep(10)


in_pin = 3
channel = 3

def flow_rate(T, t):
    num_pulses = 0
    prev_x = None
    start_time = time.time()
    curr_time = time.time()
    while curr_time < start_time + T:
        x = gpio.input(in_pin)
        time.sleep(t)
        if x == 0 and prev_x == 1:
            num_pulses += 1
        prev_x = x
        curr_time = time.time()
    rate = float(60 * num_pulses / (T * 500))
    return rate

sample_period = 1
sampling_rate = 1/4000

prev_x = None
while True:
    x = flow_rate(sample_period, sampling_rate)
    if prev_x != x:
        now = datetime.now()
        print (f"{now}: {x:.2f}")
    prev_x = x