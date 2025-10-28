import RPi.GPIO as gpio
import time
import random
from datetime import datetime
from math import trunc

# pin 3 is data
# pin 5 is clock
dpin = 3
cpin = 5


gpio.setwarnings(False)
gpio.setmode(gpio.BOARD)
gpio.setup(cpin, gpio.OUT)
gpio.setup(dpin, gpio.IN)


# 1 Hz = 1s
# 1KHz = 1ms
# 1Mhz = 1us
f = 500 ; # unit Khz
Duty = (50, 50) ; # duty cycle
sample = 0; # 0 positive edge, 1 negative edge
prev_reading = None
n = 1000; # number of samples


### program
T = 1e3/f ; # unit us
onT = T*Duty[0]/100
offT = T*Duty[1]/100
assert(Duty[0] + Duty[1] == 100)

data = 0;
j = 0
ignore = True
skip_n_after_ignore = 0
num_bits_in_group = 10
num_readings = 1
all_readings = []
mreading = []

def sample_data():
    global data, ignore, j
    global skip_n_after_ignore
    global mreading
    
    x = gpio.input(dpin)
    # Not sure why do we need to put this time otherwise it doesn't work
    time.sleep(1/1e6)
    if ignore and x:
        return
    ignore = False

    if skip_n_after_ignore:
        skip_n_after_ignore -= 1
        return

    data |= (x << j)
    if (j == (num_bits_in_group-1)):
        x = (data >> 1)%128
        if (x >= 32 and x <= 127):
            mreading.append(chr(x))
        data = 0
        j = 0
    else:
        j += 1

def get_reading():
    global mreading
    global n
    for i in range(n):
        # positive cycle
        gpio.output(cpin, gpio.HIGH)
        if not sample:
            sample_data()
        time.sleep(onT/1e6)

        # negative cycle
        gpio.output(cpin, gpio.LOW)
        if sample:
            sample_data()
        time.sleep(offT/1e6)

    mreading = "".join(mreading)
    #print (mreading)
    reading = mreading[4:12]
    #print (f"reading = {mreading}")
    return reading


while True:
    # clear all variables
    data = 0
    j = 0
    ignore = True
    skip_n_after_ignore = 0
    mreading = []
    
    reading = get_reading()
    if reading != prev_reading:
        ts = datetime.now()
        all_readings.append((ts.strftime("%m/%d/%Y %H:%M:%S"), reading))
        if len(all_readings) == num_readings:
            file = open('meter_data.txt', 'a')
            for x in all_readings:
                file.write(str(x) + "\n")
            file.close()
            # Also write to web file
            file = open('/var/www/html/meter_data.txt', 'a')
            for x in all_readings:
                file.write(str(x) + "\n")
            file.close()
            all_readings.clear()

    prev_reading = reading
    time.sleep(10)


print (get_reading())    
