import tensorflow as tf
import pickle
from keras.models import Sequential
from keras.layers import Dense
from keras.layers import Dropout

reset_model = True
model_name = 'water_meter_3'
no_epochs = 500
batch_size = 32
alpha = 0.25
gamma = 2.0


# this is where my data is
data_dir_path = '/Users/manasvinisingh/Projects/sf2023'

#data = input("which data?"
data = '2nd'
if data == "1st":
    with open(data_dir_path + '/data/data_train.pickle', 'rb') as f:
        all_x_s, all_y_s = pickle.load(f)

    with open(data_dir_path + '/data/data_dev.pickle', 'rb') as f:
        x_dev, all_y_s_dev = pickle.load(f)

    validation_data = x_dev, all_y_s_dev
    x_train = all_x_s
    y_train = all_y_s

if data == "2nd":
    with open(data_dir_path + '/data/data_train_2.pickle', 'rb') as f:
        x_train, y_train = pickle.load(f)

    with open(data_dir_path + '/data/data_dev_2.pickle', 'rb') as f:
        x_dev, y_dev = pickle.load(f)

    validation_data = x_dev, y_dev


#model_type = input("model type?")
model_type='fnn'


def my_first_flush_model():
    model = Sequential()
    model.add(Dense(32, input_shape=(17,), activation='relu'))
    model.add(Dense(64, activation='relu'))
    model.add(Dropout(0.4))
    model.add(Dense(16, activation='relu'))
    model.add(Dropout(0.2))
    model.add(Dense(16, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(7, activation='sigmoid'))
    return model


if reset_model and model_type == "fnn":
    model = my_first_flush_model()
else:
    print('loading ' + model_name)
    model = tf.keras.models.load_model(model_name + '.h5')

#optimizer = tf.keras.optimizers.experimental.SGD(learning_rate=0.001)
optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)

loss = tf.keras.losses.BinaryCrossentropy()

model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.BinaryAccuracy()])


# MODEL TRAINING
model.fit(x_train, y_train, validation_data=validation_data,
          batch_size=batch_size, epochs=no_epochs, callbacks=[])
model.save(model_name + '.h5')

# Load and predict again
model.evaluate(x_train, y_train, batch_size=batch_size)