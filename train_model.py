import tensorflow as tf
import pickle
from keras.models import Sequential
from keras.layers import Dense
from keras.layers import Dropout, Conv1D
from keras.utils import to_categorical
import matplotlib.pyplot as plt

data_format = 1
reset_model = False
model_name = 'new_model'
no_epochs = 5000
batch_size = 32
alpha = 0.25
gamma = 2.0
all_history = {
    'loss' : [],
    'categorical_accuracy' : [],
    'val_loss' : [],
    'val_categorical_accuracy' : []
}

# this is where my data is
data_dir_path = '/Users/manasvinisingh/Projects/sf2023'

#data = input("which data?")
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
    with open(data_dir_path + f'/data/data_train{data_format}.pickle', 'rb') as f:
        x_train, y_train = pickle.load(f)

    with open(data_dir_path + f'/data/data_dev{data_format}.pickle', 'rb') as f:
        x_dev, y_dev = pickle.load(f)

    y_dev = to_categorical(y_dev, num_classes=8)


#model_type = input("model type?")
model_type='fnn'

def my_first_flush_model():
    model = Sequential()
    if data_format == 1:
        model.add(Dense(1024, input_shape=(16,), activation='relu'))
        model.add(Dense(512, activation='relu'))
        model.add(Dense(256, activation='relu'))
    else:
        model.add(Dense(256, input_shape=(17,), activation='relu'))
    model.add(Dense(128, activation='relu'))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    # model.add(Dropout(0.2))
    model.add(Dense(16, activation='relu'))
    # model.add(Dropout(0.2))
    model.add(Dense(16, activation='relu'))
    model.add(Dense(8, activation='softmax'))
    return model


if reset_model and model_type == "fnn":
    model = my_first_flush_model()
    for key in all_history.keys():
        all_history[key] = []
else:
    print('loading ' + model_name)
    model = tf.keras.models.load_model(model_name + '.h5')
    with open(model_name + ".history.saved", 'rb') as fin:
        all_history = pickle.load(fin)

#optimizer = tf.keras.optimizers.experimental.SGD(learning_rate=0.001)
optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)

loss = tf.keras.losses.CategoricalCrossentropy()


model.compile(optimizer, loss=loss, metrics=[tf.keras.metrics.categorical_accuracy])
model.summary()

# MODEL TRAINING
y_train = to_categorical(y_train, num_classes=8)
validation_data = x_dev, y_dev
print (x_train.shape)
print (y_train.shape)
print (x_dev.shape)
print (y_dev.shape)
history = model.fit(x_train, y_train, validation_data=validation_data,
          batch_size=batch_size, epochs=no_epochs, callbacks=[])

## Append into history
for item in ("loss", "categorical_accuracy", "val_loss", "val_categorical_accuracy"):
    all_history[item].extend(history.history[item])

model.save(model_name + '.h5')
# save history as well
with open(model_name + ".history.saved", 'wb') as fout:
    pickle.dump((all_history), fout, pickle.HIGHEST_PROTOCOL)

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