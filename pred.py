import tensorflow as tf
import pickle
import numpy as np
from keras.models import Sequential
from keras.layers import Dense
from keras.utils import to_categorical

label2num = {
    'f' : 1,
    'w' : 2,
    's' : 3,
    'l' : 4,
    'h' : 5,
    'fw' : 6,
    'dw' : 7
}

water_appliance = {
    "f" : False,
    "w" : False,
    "s" : False,
    "l" : False,
    "h" : False,
    "fw" : False,
    "dw" : True,
}

data_dir_path = '/Users/manasvinisingh/Projects/sf2023'
with open(data_dir_path + '/data/data_train1.pickle', 'rb') as f:
    x_train, y_train = pickle.load(f)

y_train = to_categorical(y_train, num_classes=8)

model_name = 'base_model'

print('loading ' + model_name)
model = tf.keras.models.load_model(model_name + '.h5')
optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)
loss = tf.keras.losses.CategoricalCrossentropy()
model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.CategoricalAccuracy()])

model.evaluate(x_train, y_train, batch_size=32)

new_y = []
new_x = []
i = 0

for a in water_appliance:
    if water_appliance[a]:
        index = label2num[a] - 1
        for y in list(y_train):
            if y[index] == 1:
                new_y.append(y)
                new_x.append(list(x_train)[i])
            i += 1


new_x = np.array(new_x)
new_y = np.array(new_y)
model.evaluate(new_x, new_y, batch_size=32)