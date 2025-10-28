from datetime import date

today = date.today()
formatted_date = str(today.strftime('%m/%d/%Y'))

fname = "../data/meter_data_saved.txt"
with open(fname, 'r') as fin:
    data = fin.read()
flow_data = data.split('\n')

start = 0
end = 0
count = 0
last_reading = flow_data[-1]


for date in flow_data:
    if date[2:12] == formatted_date:
        count += 1
        if count == 1:
            start = int(date[-10:-2])
        if date == last_reading:
            end = int(date[-10:-2])

print ((end-start)/10)