import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

#GRAPHS

data = pd.read_csv(r'/Users/manasvinisingh/downloads/water_pulses_per_hour.csv')

y = data['value']
y = y[::-1]
x = []
for i in range(len(y)):
    x.append(i)
plt.plot(x, y)
plt.show()

data_2 = pd.read_csv(r'/Users/manasvinisingh/downloads/water_pulses_per_second.csv')

x_s = data_2['timestamp_PST']
y_s = data_2['value']

y_2 = []
for i in y_s:
    y_2.append(i)
y_2 = y_2[::-1]
x_2 = []
for i in range(len(y_2)):
    x_2.append(i)
plt.plot(x_2, y_2)
plt.show()

#PI CHARTS

b1 = 0
b2 = 0
b3 = 0
b4 = 0
b5 = 0
b6 = 0
b7 = 0
b8 = 0
b9 = 0
for i in y:
    if 0 <= i >= 1:
        b1 += 1
    if 1 < i >= 5:
        b2 += 1
    if 5 < i >= 10:
        b3 += 1
    if 10 < i >= 15:
        b4 += 1
    if 15 < i >= 20:
        b5 += 1
    if 20 < i >= 30:
        b6 += 1
    if 30 < i >= 40:
        b7 += 1
    if 40 < i >= 60:
        b8 += 1
    if 60 < i >= 100:
        b9 += 1
chart_data = [b1, b2, b3, b4, b5, b6, b7, b8, b9]
labels = [f'0-1-{b1}',f'1-5-{b2}',f'5-10-{b3}',f'10-15-{b4}',f'15-20-{b5}',f'20-30-{b6}',f'30-40-{b7}',f'40-60-{b8}',f'60-100-{b9}']
fig1, ax1 = plt.subplots()
ax1.pie(chart_data, labels=labels, autopct='%1.1f%%',
        shadow=True, startangle=90)
ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.

plt.show()