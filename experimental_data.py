import tensorflow as tf
import numpy as np
import pickle
from keras.models import Sequential
from keras.layers import Dense
from keras.layers import Dropout
from keras.utils import to_categorical
import matplotlib.pyplot as plt

batch_size = 32
no_epochs = 500
data_dir_path = '/Users/manasvinisingh/Projects/sf2023/data'
reset_model = True
model_name = 'base_model_no_additional_values'
all_history = {
    'loss' : [],
    'categorical_accuracy' : [],
    'val_loss' : [],
    'val_categorical_accuracy' : []
}


# Open both data files without time and without order
with open(data_dir_path + '/data_wo_time.pickle', 'rb') as f:
    x_train_wo_time, y_train_wo_time, x_dev_wo_time, y_dev_wo_time = pickle.load(f)

with open(data_dir_path + '/data_wo_order.pickle', 'rb') as f:
    x_train_wo_order, y_train_wo_order, x_dev_wo_order, y_dev_wo_order = pickle.load(f)

data = 'none'

if data == 'time':
    x_train = x_train_wo_time
    y_train = y_train_wo_time
    x_dev = x_dev_wo_time
    y_dev = y_dev_wo_time
if data == 'order':
    x_train = x_train_wo_order
    y_train = y_train_wo_order
    x_dev = x_dev_wo_order
    y_dev = y_dev_wo_order
if data == 'none':
    x_train = [x[:-1] for x in x_train_wo_time]
    y_train = y_train_wo_time
    x_dev = [x[:-1] for x in x_dev_wo_time]
    y_dev = y_dev_wo_time


x_train = np.array(x_train)
x_dev = np.array(x_dev)

print(x_train.shape)
print(y_train.shape)
print(x_dev.shape)
print(y_dev.shape)

y_dev = to_categorical(y_dev, num_classes=8)
y_train = to_categorical(y_train, num_classes=8)


def my_first_flush_model():
    model = Sequential()
    model.add(Dense(256, input_shape=(15,), activation='relu'))
    model.add(Dense(128, activation='relu'))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dropout(0.2))
    model.add(Dense(16, activation='relu'))
    model.add(Dropout(0.2))
    model.add(Dense(8, activation='softmax'))
    return model


if reset_model:
    model = my_first_flush_model()
    for key in all_history.keys():
        all_history[key] = []
else:
    print('loading ' + model_name)
    model = tf.keras.models.load_model(model_name + '.h5')
    with open(model_name + ".history.saved", 'rb') as fin:
        all_history = pickle.load(fin)


optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)

loss = tf.keras.losses.CategoricalCrossentropy()

model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.categorical_accuracy])

history = model.fit(x_train, y_train, validation_data=(x_dev, y_dev),
                    batch_size=batch_size, epochs=no_epochs, callbacks=[])


for item in ("loss", "categorical_accuracy", "val_loss", "val_categorical_accuracy"):
    all_history[item].extend(history.history[item])

model.save(model_name + '.h5')


# save history as well
with open(model_name + ".history.saved", 'wb') as fout:
    pickle.dump(all_history, fout, pickle.HIGHEST_PROTOCOL)

## Plot
fig, (ax1, ax2) = plt.subplots(2)
ax1.plot(all_history['loss'],  color='r')
ax1.plot(all_history['val_loss'], color='b')
ax1.set_title('Loss')
ax2.plot(all_history['categorical_accuracy'], color='r')
ax2.plot(all_history['val_categorical_accuracy'], color='b')
ax2.set_title('Accuracy')
plt.show()

# Load and predict again
model.evaluate(x_dev, y_dev, batch_size=batch_size)