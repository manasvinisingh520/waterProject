import tensorflow as tf
import pickle
import numpy as np
import random
from keras.models import Sequential
from keras.layers import Dense
from keras.layers import Dropout, Conv1D
from keras.utils import to_categorical
import matplotlib.pyplot as plt
from datetime import datetime
from datetime import timedelta
from sklearn.metrics import confusion_matrix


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


#converting number back into time format
def reverse_time(number):
    hours = int(number/60)
    minutes = '%02d' % (number - (hours*60))
    return(str(hours) + ":" + str(minutes))


label2num = {
    'f' : 1,
    'w' : 2,
    's' : 3,
    'l' : 4,
    'h' : 5,
    'fw' : 6,
    'dw' : 7
}

num2label = ['N', 'f', 'w', 's', 'l', 'h', 'f+w', 'dw']

day = 17
batch_size = 32
alpha = 0.25
gamma = 2.0
data_dir_path = '/Users/manasvinisingh/Projects/sf2023'
date = f'2023-02-{day+1:02}'

model_name = 'new_model'

with open(data_dir_path + '/data/plot_data.pickle', 'rb') as f:
    x_all, y_all, text_all = pickle.load(f)

x_s = x_all[day]
y_s = y_all[day]
plt.plot(x_s, y_s)
labels = text_all[day]

for index, l in enumerate(labels):
    x_coor = x_s[index]
    y_coor = y_s[index] + 0.001
    tag = ""
    for _ in l:
        tag += num2label[_]
    plt.text(x_coor, y_coor, tag, fontsize=8)

x_test = []
y_test = []

## creat x coordinate for test data points
mdata = []
if True:
    #creating x data and y data
    x_s = y_all[day]
    for i in range(8, 1440-10):
        labels = text_all[day][i]
        x = x_s[i-7:i+8]
        if sum(x) == 0:
            continue
        mdata.append(i)
        x.append((i/1440))
        x_test.append(x)
        if len(labels) == 0:
            y_test.append(0)
        else:
            y_test.append(labels[0])

    y_test = to_categorical(y_test, num_classes=8)
    x_test = np.array(x_test)
    y_test = np.array(y_test)

## Random test data
if False:
    x_test = []
    y_test = []
    while True:
        day = random.randint(0, 17)
        minute = random.randint(8, 1440-10)
        xs = [y_all[day][minute - i] for i in range(-7, 8)]
        xs.append(minute/1440)
        labels =  text_all[day][minute]
        # if no current label, then skip
        if len(labels) == 0 and random.randint(1,100) > 1:
            continue

        if len(x_test) < 1000:
            x_test.append(xs)
            if len(labels) == 0:
                y_test.append(0)
            else:
                y_test.append(labels[0])
            continue
        break
    y_test = to_categorical(y_test, num_classes=8)
    x_test = np.array(x_test)
    y_test = np.array(y_test)

model = tf.keras.models.load_model(model_name + '.h5')
optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)
loss = tf.keras.losses.CategoricalCrossentropy()
model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.categorical_accuracy])
model.summary()

model.evaluate(x_test, y_test, batch_size=32)
y_hats = model.predict(x_test, batch_size=32)
y_pred = np.argmax(y_hats, axis=1, keepdims=True)
y_labels = np.argmax(y_test, axis=1, keepdims=True)

# Print confusion metric
#print (confusion_matrix(y_labels, y_pred))
for i, label in enumerate(y_pred):
    label = label[0]
    if label == 0:
        continue
    plt.text(mdata[i], y_all[day][mdata[i]]+0.01, num2label[label], fontsize=8, color='r')

plt.show()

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
            f.append(y_all[day][mdata[i]])
        if a[0] == 2:
            w.append(y_all[day][mdata[i]])
        if a[0] == 3:
            s.append(y_all[day][mdata[i]])
        if a[0] == 4:
            l.append(y_all[day][mdata[i]])
        if a[0] == 5:
            h.append(y_all[day][mdata[i]])
        if a[0] == 6:
            fw.append(y_all[day][mdata[i]])
        if a[0] == 7:
            dw.append(y_all[day][mdata[i]])

toilet = [round(sum(f),2), round(sum(f)*0.007,2)]
sink = [round(sum(w),2), round(sum(w)*0.007,2)]
shower = [round(sum(s),2), round(sum(s)*0.007,2)]
laundry = [round(sum(l),2), round(sum(l)*0.007,2)]
hose = [round(sum(h),2), round(sum(h)*0.007,2)]
flush_and_wash = [round(sum(fw),2), round(sum(fw)*0.007,2)]
dishwasher = [round(sum(dw),2), round(sum(dw)*0.007,2)]

d_entry = f"{date} - toilet:{toilet}, sink:{sink}, shower:{shower}, laundry:{laundry}, hose:{hose}, flush and wash:{flush_and_wash}, dishwasher:{dishwasher} \n"

#with open(data_dir_path + '/data/final_data.txt', 'a') as f:
#    f.write(d_entry + '\n')