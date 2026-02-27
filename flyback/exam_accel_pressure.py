import adafruit_bmp3xx
import time
import board
import smbus

# I2C setup
i2c = board.I2C()  # uses board.SCL and board.SDA
bmp = adafruit_bmp3xx.BMP3XX_I2C(i2c)

bmp.pressure_oversampling = 4
bmp.temperature_oversampling = 1
bmp.sea_level_pressure = 1009.8551

def setupicm42670():
    bus.write_byte_data(0x68, 0x1F, 0x0F)
    time.sleep(0.1)
    bus.write_byte_data(0x68, 0x07, 0x00)
    time.sleep(0.1)

f = open("data.csv",mode='w')
f.write("time,pressure,altitude,ax,ay,az\n")
start_time = time.perf_counter()
while True:
    f.write(f"{time.perf_counter()-start_time},{bmp.altitude}\n")
    print(f"Altitude: {bmp.altitude}")
    time.sleep(0.0001)
    f.flush()
