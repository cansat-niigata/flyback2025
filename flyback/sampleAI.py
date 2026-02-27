import smbus
import time

# BMP390のI2Cアドレス
DEVICE_ADDRESS = 0x76
bus = smbus.SMBus(1)

def setup_bmp390():
    # BMP390の初期化
    bus.write_byte_data(DEVICE_ADDRESS, 0x1D, 0x00)  # ODR_CONFIG
    bus.write_byte_data(DEVICE_ADDRESS, 0x1C, 0x00)  # OSR_CONFIG
    bus.write_byte_data(DEVICE_ADDRESS, 0x18, 0x00)  # FIFO_SEL
    time.sleep(0.5)
    bus.write_byte_data(DEVICE_ADDRESS, 0x1D, 0x01)
    bus.write_byte_data(DEVICE_ADDRESS, 0x1C, 0x55)
    bus.write_byte_data(DEVICE_ADDRESS, 0x18, 0x02)
    time.sleep(0.5)

def read_sensor_data():
    # 温度データ取得
    temp_data = [bus.read_i2c_block_data(DEVICE_ADDRESS, 0x09 - i, 1)[0] for i in range(3)]
    raw_temperature = temp_data[0] * (2 ** 16) + temp_data[1] * (2 ** 8) + temp_data[2]
    temperature = raw_temperature / (2 ** 16)
    # 気圧データ取得
    press_data = [bus.read_i2c_block_data(DEVICE_ADDRESS, 0x06 - i, 1)[0] for i in range(3)]
    raw_pressure = press_data[0] * (2 ** 16) + press_data[1] * (2 ** 8) + press_data[2]
    pressure = raw_pressure / (2 ** 6) / 100  # hPa
    return temperature, pressure

def calculate_altitude(pressure):
    sea_level_pressure = 1013.25  # 標準大気圧[hPa]
    altitude = (((sea_level_pressure / pressure) ** (1 / 5.257) - 1) * 300) / 0.0065
    return altitude

if __name__ == "__main__":
    setup_bmp390()
    while True:
        try:
            temperature, pressure = read_sensor_data()
            altitude = calculate_altitude(pressure)
            print(f":temperature {temperature:.2f} ℃, :pressure: {pressure:.2f} hPa, altitude: {altitude:.2f} m")
            time.sleep(1)
        except KeyboardInterrupt:
            print("終了します")
            break
