import smbus
from time import sleep

DEVICE_ADDRESS = 0x77
bus = smbus.SMBus(1)

pressure = 0
altitude = 0
temperature = 0
raw_temperature = 0
temp_data = 0
sea_level_pressure = 101476  # 標準海面気圧[hPa]

def setup_bmp390():
    global sea_level_pressure
    print(bus.read_i2c_block_data(DEVICE_ADDRESS, 0x00, 1))
    print(bus.read_i2c_block_data(DEVICE_ADDRESS, 0x03, 4))
    bus.write_byte_data(DEVICE_ADDRESS, 0x1B, 0x33)
    bus.write_byte_data(DEVICE_ADDRESS, 0x1D, 0b00000100)#0x02
    bus.write_byte_data(DEVICE_ADDRESS, 0x1C, 0x02)#0x05
    bus.write_byte_data(DEVICE_ADDRESS, 0x1F, 0b00000100)
    print(bus.read_i2c_block_data(DEVICE_ADDRESS, 0x1C,1))
    print(bus.read_i2c_block_data(DEVICE_ADDRESS, 0x1D,1))

    for i in range(5):
        read_sensor_data(bus)
    
    sum_pres=0
    for i in range(10):
        read_sensor_data(bus)

        sum_pres+=pressure
    sea_level_pressure=sum_pres/10
    print(f"std_pres:{sea_level_pressure}")

# 気圧と温度のデータの取得
def read_sensor_data(bus):
    # 温度データの取得
    global temp_data, temperature,raw_temperature
    temp_data = [0,0,0]
    #try:
    for i in range(3):
        temp_data[i] = bus.read_i2c_block_data(DEVICE_ADDRESS, 0x09 - i, 1)
    raw_temperature = temp_data[0][0] * (2 ** 16) + temp_data[1][0] * (2 ** 8) + temp_data[2][0]
    temperature = raw_temperature / (2 ** 16)

    # 気圧データの取得
    global press_data, pressure
    press_data = [0,0,0]
    for i in range(3):
        press_data[i] = bus.read_i2c_block_data(DEVICE_ADDRESS, 0x06 - i, 1)
    raw_pressure = press_data[0][0] * (2 ** 16) + press_data[1][0] * (2 ** 8) + press_data[2][0]
    pressure = float(raw_pressure)/ (2 ** 6)
    #pressure /= 100 #Pa to hPa
    return temperature, pressure,press_data[1]
#except Exception as e:
    #print(e)
    #print('bmp581 error')

# 高度の算出
def calculate_altitude():
    read_sensor_data(bus)
    altitude = ((((sea_level_pressure / pressure) ** (1 / 5.257)) - 1) * 300) / 0.0065
    return altitude

def kijunhyoko():
    global altgnd
    for i in range(1000):
        if i > 49:
            altitude = calculate_altitude() 
            altgnd += altitude
    altgnd /= 950

"""--------------------------制御----------------------------"""
def rising_detect(): #zyouzyoukenti
    global sequence, GtoM, altitude
    altitude = calculate_altitude()
    GtoM = altitude - altgnd
    if GtoM > 10: #GtoM = koudo
        sequence = 0.5
        
def falling_detect(): #rakkakenti
    global sequence, GtoM, altitude
    altitude = calculate_altitude() 
    GtoM = altitude - altgnd
    if GtoM < 0.5:
        
        sequence = 1

def main():
    setup_bmp390()
    global pressure,temperature,press_data
    while True:
        try:
            #bus.write_byte_data(DEVICE_ADDRESS,PWR_CTRL,0x23)
            #sleep(0.1)

            #print(bus.read_i2c_block_data(DEVICE_ADDRESS,STATUS, 1))
            #print(bus.read_i2c_block_data(DEVICE_ADDRESS,ERR_REG, 1))
            #print(bus.read_i2c_block_data(DEVICE_ADDRESS,PWR_CTRL, 1))
            #print(bus.read_i2c_block_data(DEVICE_ADDRESS,CONFIG, 1))

            read_sensor_data(bus)
            altitude = calculate_altitude()
        
            print(f'pressure:{pressure}')
            print(f'altitude:{altitude}')
            print(f'temperature:{temperature}')
            #print(bus.read_i2c_block_data(DEVICE_ADDRESS, 0x04, 3))  
            sleep(0.1)
        except KeyboardInterrupt:
            print('Program STOP....')
            break

if __name__=="__main__":
    print('start')
    main()

