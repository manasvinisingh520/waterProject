import random
import matplotlib.pyplot as plt
import numpy as np
import pickle
import tensorflow as tf
import datetime

## set the seed for repeatability
random.seed(100011212)

"""
data format:
 0: (17x1 where time window is [-7, +7], ordersum, time)
 1: (15x2) vector
"""
data_format = 1

data_dir_path = '/Users/manasvinisingh/Projects/sf2023/data'

fname = "../data/meter_data_saved.txt"
with open(fname, 'r') as fin:
    data = fin.read()
flow_data = data.split('\n')


label2num = {
    'f' : 1,
    'w' : 2,
    's' : 3,
    'l' : 4,
    'h' : 5,
    'f+w' : 6,
    'dw' : 7
}

num2label = ['N', 'f', 'w', 's', 'l', 'h', 'f+w', 'dw']

def time_to_index(time):
    """
    Normal time to minutes
    :param time: 4:12
    :return: 252
    """
    n_time = time.split(":")
    index = (int(n_time[0])*60) + int(n_time[1])
    return index

def gallons_to_dec(g):
    """
    Meter text reading into float
    :param g: 0000263
    :return: 26.3
    """
    return float(int(g)/10)

def random_num():
    """
    Generate a random number between 1 to 100
    :return:
    """
    return random.randint(1, 100)

def order_sum(lst):
    s = 0
    ind = 0
    for i in lst:
        s += (i * 2**ind)
        ind += 1
    ## Normalize the ordered sum
    ## Multiplying by 16 because that is largest input
    dnm = sum([2**i for i in range(16)]) * 16
    s = s/dnm
    return s

def date_format(date):
    date = date.split("-")
    year = date[0][2:]
    month = date[1]
    day = date[2]
    return month + "/" + day + "/" + year

current_date = "02/01/2023"
prev_gallon = 33.1
prev_date = None
twindow = 7
model_name = 'new_model'

x_all = []
y_all = []
text_all = []

x_s = [i for i in range(24 * 60)]
y_s = [0 for i in range(24 * 60)]


## reset current date
current_date = "02/01/2023"
for data in flow_data:
    new_data = data.replace("(", "")
    new_data = new_data.replace(")", "")
    new_data = new_data.replace("'", "")
    lst = new_data.split(" ")
    date = lst[0]
    time = lst[1]
    # some readings are not captured correctly, ignore them
    if len(lst[2]) != 8 or lst[2].isnumeric() == False:
        continue
    gallons = gallons_to_dec(lst[2])

    # We collected all the data for current date
    if date != current_date:
        x_all.append(x_s)
        y_all.append(y_s)
        # Now change to new day
        current_date = date
        x_s = [i for i in range(24 * 60)]
        y_s = [0 for i in range(24 * 60)]

    # collect the data into current day
    t_index = time_to_index(time)
    delta_g = max(gallons - prev_gallon, 0)
    prev_gallon = gallons
    y_s[t_index] += delta_g

## add last day of data
x_all.append(x_s)
y_all.append(y_s)

x = []

for y in y_all:
    for minute in range(7, 1433):
        xs = y[minute-7:minute+8]
        if len(xs) != 15:
            print(minute)
        xs.append(minute/1440)
        x.append(xs)

x = np.array(x)
print(x)

model = tf.keras.models.load_model(model_name + '.h5')
optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)
loss = tf.keras.losses.CategoricalCrossentropy()
model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.categorical_accuracy])
model.summary()

y_hats = model.predict(x, batch_size=32)
y_pred = np.argmax(y_hats, axis=1, keepdims=True)

f = []
w = []
s = []
l = []
h = []
fw = []
dw = []

for i, a in enumerate(y_pred):
    if a[0] == 0:
        continue
    else:
        if a[0] == 1:
            f.append(x[i][7])
        if a[0] == 2:
            w.append(x[i][7])
        if a[0] == 3:
            s.append(x[i][7])
        if a[0] == 4:
            l.append(x[i][7])
        if a[0] == 5:
            h.append(x[i][7])
        if a[0] == 6:
            fw.append(x[i][7])
        if a[0] == 7:
            dw.append(x[i][7])

toilet = [round(sum(f),2), round(sum(f)*0.007,2)]
sink = [round(sum(w),2), round(sum(w)*0.007,2)]
shower = [round(sum(s),2), round(sum(s)*0.007,2)]
laundry = [round(sum(l),2), round(sum(l)*0.007,2)]
hose = [round(sum(h),2), round(sum(h)*0.007,2)]
flush_and_wash = [round(sum(fw),2), round(sum(fw)*0.007,2)]
dishwasher = [round(sum(dw),2), round(sum(dw)*0.007,2)]

y_pred = list(y_pred)
y_pred = [y_pred[i:i+1427] for i in range(0,len(y_pred),1427)]
print(len(y_pred))

date = "02/01/23"
for y in y_pred:
    f = []
    w = []
    s = []
    l = []
    h = []
    fw = []
    dw = []

    for i, a in enumerate(y):
        if a[0] == 0:
            continue
        else:
            if a[0] == 1:
                f.append(x[i][7])
            if a[0] == 2:
                w.append(x[i][7])
            if a[0] == 3:
                s.append(x[i][7])
            if a[0] == 4:
                l.append(x[i][7])
            if a[0] == 5:
                h.append(x[i][7])
            if a[0] == 6:
                fw.append(x[i][7])
            if a[0] == 7:
                dw.append(x[i][7])

    toilet = [round(sum(f), 2), round(sum(f) * 0.007, 2)]
    sink = [round(sum(w), 2), round(sum(w) * 0.007, 2)]
    shower = [round(sum(s), 2), round(sum(s) * 0.007, 2)]
    laundry = [round(sum(l), 2), round(sum(l) * 0.007, 2)]
    hose = [round(sum(h), 2), round(sum(h) * 0.007, 2)]
    flush_and_wash = [round(sum(fw), 2), round(sum(fw) * 0.007, 2)]
    dishwasher = [round(sum(dw), 2), round(sum(dw) * 0.007, 2)]


    d_entry = f"{date} - toilet:{toilet}, sink:{sink}, shower:{shower}, laundry:{laundry}, hose:{hose}, flush and wash:{flush_and_wash}, dishwasher:{dishwasher} \n"

    #with open(data_dir_path + '/final_data.txt', 'a') as f:
        #f.write(d_entry + '\n')

    date = datetime.datetime.strptime(date, "%m/%d/%y")
    new_date = str(date + datetime.timedelta(days=1))
    date = new_date.split()
    date = date[0]
    date = date_format(date)