# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT

import time

import board

import adafruit_bmp3xx



# I2C setup
i2c = board.I2C()  # uses board.SCL and board.SDA
# i2c = board.STEMMA_I2C()  # For using the built-in STEMMA QT connector on a microcontroller
bmp = adafruit_bmp3xx.BMP3XX_I2C(i2c,0x76)

# SPI setup
# from digitalio import DigitalInOut, Direction
# spi = board.SPI()
# cs = DigitalInOut(board.D5)
# bmp = adafruit_bmp3xx.BMP3XX_SPI(spi, cs)
bmp.device_address = 0x76
bmp.pressure_oversampling = 8
bmp.temperature_oversampling = 2

def set_initial_pressure():
    print('set initial pressure')
    tmp = 0
    for i in range(10):
        tmp+=bmp.pressure
        #time.sleep(0.2)
    bmp.sea_level_pressure = tmp/10
    print(f"initial_pressure: {bmp.sea_level_pressure}")

f = open("data.csv",mode='w')
f.write("time,pressure,altitude\n")
start_time = time.perf_counter()

set_initial_pressure()
while True:
    f.write(f"{time.perf_counter()},{bmp.pressure},{bmp.altitude}\n")
    print(f"Time: {time.perf_counter()} Altitude: {bmp.altitude}")
    f.flush()
    time.sleep(0.01)
