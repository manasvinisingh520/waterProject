import random
import matplotlib.pyplot as plt
import numpy as np
import pickle

## set the seed for repeatability
random.seed(100011212)

"""
data format:
 0: (17x1 where time window is [-7, +7], ordersum, time)
 1: (15x2) vector
"""
data_format = 1

data_dir_path = '/Users/manasvinisingh/Projects/sf2023/data'

fname = "../data/meter_data.txt"
with open(fname, 'r') as fin:
    data = fin.read()
flow_data = data.split('\n')

fname = "../data/water_spreadsheet.txt"
with open(fname, 'r') as f:
    data = f.read()
label_data = data.split('\n')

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

def w_appliance(i, l):
    """
    Get the label for current point based on start and end on previous time stamps
    :param i: index of current point
    :param l: all of the annotation data for current date
    :return: label for current point
    """
    answer = []
    if l[i] != 0 and (l[i][-1] != 's' or l[i][-1] != 'e'):
        answer.append(label2num[l[i]])
    for appliance in ['w', 'h', 's', 'l', 'dw', 'f+w']:
        index = i
        while True:
            label = l[index]
            if label != 0 and label[:-1] == appliance:
                if label[-1] == 's':
                    ans = label2num[label[:-1]]
                    answer.append(ans)
                    break
                if label[-1] == 'e':
                    break
            if index == 0:
                break
            index -= 1
    return answer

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


def isfloat(num):
    try:
        float(num)
        return True
    except ValueError:
        return False

current_date = "02/01/2023"
prev_gallon = 33.1
prev_date = None
textallindex = 0
plot = True
plot_all = True
twindow = 7
nosamples = 10000
nosamplesdev = 2000

x_all = []
y_all = []
text_all = []

x_s = [i for i in range(24 * 60)]
y_s = [0 for i in range(24 * 60)]
text_s = [[] for i in range(24 * 60)]
on_apps = []

for lno, l_data in enumerate(label_data):
    if lno == 0:
        # First line is header row
        continue
    day, start_time, end_time, label = l_data.split(",")
    label = label.strip()

    # TBD : Ingore unknowns for now
    if label == 'u':
        continue

    # All data collected from previous day
    if day != current_date:
        text_all.append(text_s)
        # Reset text_s
        text_s = [[] for i in range(24 * 60)]
        # Change date to new date
        current_date = day

    # convert time to index
    start_time = time_to_index(start_time)
    if end_time == "":
        end_time = start_time
    else:
        end_time = time_to_index(end_time)

    for _ in range(start_time, end_time+1):
        text_s[_].append(label2num[label])

text_all.append(text_s)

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
    if len(lst[2]) != 8 or isfloat(lst[2]) is False:
        print(lst[2])
        continue
    gallons = gallons_to_dec(lst[2])

    # We collected all the data for current date
    if date != current_date:
        x_all.append(x_s)
        y_all.append(y_s)
        # Also plot the data if enabled
        if plot:
            if textallindex < 18:
                labels = text_all[textallindex]
                for index, l in enumerate(labels):
                    x_coor = x_s[index]
                    y_coor = y_s[index] + 0.05
                    tag = ""
                    for _ in l:
                        tag += num2label[_]
                    plt.text(x_coor, y_coor, tag, fontsize=7)
            plt.plot(x_s, y_s)
            plt.title(f"Day of {current_date}")
            plt.show()
            textallindex += 1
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
# Also plot the data if enabled
if plot and False:
    plt.plot(x_s, y_s)
    plt.title(f"Day of {current_date}")
    labels = text_all[-1]
    for l in labels:
        x_coor = x_s[labels.index(l)]
        y_coor = y_s[labels.index(l)] + 0.05
        plt.text(x_coor, y_coor, l, fontsize=7)
    plt.plot(x_s, y_s)
    plt.title(f"Day of {current_date}")
    plt.show()


i = 0
if plot_all:
    x_plot = [i for i in range(24 * 60 * 18)]
    y_plot = []
    text_plot = []
    for _ in y_all:
        if i < 18:
            for y in _:
                y_plot.append(y)
        i += 1
    for _ in text_all:
        for text in _:
            text_plot.append(text)
    for index, l in enumerate(text_plot):
        x_coor = x_plot[index]
        y_coor = y_plot[index] + 0.05
        tag = ""
        for _ in l:
            tag += num2label[_]
        plt.text(x_coor, y_coor, tag, fontsize=7)
    plt.plot(x_plot, y_plot)
    plt.show()


if True:
    # Normalizing the y's
    maximum = max([max(i) for i in y_all])

    y_ind = 0
    for x in y_all:
        ind = 0
        for i in x:
            x[ind] = i/maximum
            ind += 1
        y_all[y_ind] = x
        y_ind += 1

    ### Now create training data
    x_train = []
    y_train = []
    x_dev = []
    y_dev = []

    # positional vector
    P = np.zeros((16))
    for i in range(16):
            P[i] = np.sin(i)

    while True:
        # Pick a random day and minute
        day = random.randint(0, 17)
        minute = random.randint(8, 1440-10)
        if data_format == 0:
            xs = y_all[day][minute-7:minute+8]
        elif data_format == 1:
            xs = [y_all[day][minute - i] for i in range(-7, 8)]
            xs.append(minute/1440)
        else:
            exit(f"{data_format} not understood")
        labels =  text_all[day][minute]
        # if no current label, then skip

        if len(labels) == 0 and random.randint(1,100) > 1:
            continue

        if len(x_train) < nosamples:
            if data_format == 0:
                xs.append(order_sum(xs)) ;# Append order information
                xs.append(minute/1440)   ;# Append time
            x_train.append(xs)
            if len(labels) == 0:
                y_train.append(0)
            else:
                y_train.append(labels[0])
            continue

        if len(x_dev) < nosamplesdev:
            if data_format == 0:
                xs.append(order_sum(xs))
                xs.append(minute/1440)
            x_dev.append(xs)
            if len(labels) == 0:
                y_dev.append(0)
            else:
                y_dev.append(labels[0])
            continue
        break

    x_train = np.array(x_train)
    y_train = np.array(y_train)

    x_dev = np.array(x_dev)
    y_dev = np.array(y_dev)

    if data_format == 44:
        x_train += P
        x_dev += P

    # Create same data with no time information
    x_train_wo_time = []
    y_train_wo_time = y_train
    x_dev_wo_time = []
    y_dev_wo_time = y_dev


    if data_format == 0:
        for x in x_train:
            if len(list(x)[:-1]) != 16:
                exit()
            x_train_wo_time.append(list(x)[:-1])
        x_train_wo_time = np.array(x_train_wo_time)
        y_train_wo_time = np.array(y_train_wo_time)

        for x in x_dev:
            if len(list(x)[:-1]) != 16:
                exit()
            x_dev_wo_time.append(list(x)[:-1])
        x_dev_wo_time = np.array(x_dev_wo_time)
        y_dev_wo_time = np.array(y_dev_wo_time)


        # Create data with no order information
        x_train_wo_order = []
        y_train_wo_order = y_train
        x_dev_wo_order = []
        y_dev_wo_order = y_dev
        for x in x_train:
            x = list(x).copy()
            x.pop(-2)
            if len(x) != 16:
                exit()
            x_train_wo_order.append(x)
        x_train_wo_order = np.array(x_train_wo_order)
        y_train_wo_order = np.array(y_train_wo_order)

        for x in x_dev:
            x = list(x).copy()
            x.pop(-2)
            if len(x) != 16:
                exit()
            x_dev_wo_order.append(x)
        x_dev_wo_order = np.array(x_dev_wo_order)
        y_dev_wo_order = np.array(y_dev_wo_order)


        """with open(data_dir_path + '/data_wo_time.pickle', 'wb') as f:
            pickle.dump((x_train_wo_time, y_train_wo_time, x_dev_wo_time, y_dev_wo_time), f, pickle.HIGHEST_PROTOCOL)

        with open(data_dir_path + '/data_wo_order.pickle', 'wb') as f:
            pickle.dump((x_train_wo_order, y_train_wo_order, x_dev_wo_order, y_dev_wo_order), f, pickle.HIGHEST_PROTOCOL)

    with open(data_dir_path + f'/data_train{data_format}.pickle', 'wb') as f:
        pickle.dump((x_train, y_train), f, pickle.HIGHEST_PROTOCOL)
    with open(data_dir_path + f'/data_dev{data_format}.pickle', 'wb') as f:
        pickle.dump((x_dev, y_dev), f, pickle.HIGHEST_PROTOCOL)

    with open(data_dir_path + '/plot_data.pickle', 'wb') as f:
        pickle.dump((x_all, y_all, text_all), f, pickle.HIGHEST_PROTOCOL)"""