import smbus
import time
import struct

bus = smbus.SMBus(1)
DEVICE_ADDR = 0x68  # ܂½Í 0x69 ɐ؂èւ¦ĎµĂàǂ¢

# ZTú»iÁ¬xON, àNbNgpj
bus.write_byte_data(DEVICE_ADDR, 0x4E, 0x0E)
time.sleep(0.5)

def read_accel():
    data = bus.read_i2c_block_data(DEVICE_ADDR, 0x1F, 6)
    x = struct.unpack('<h', bytes(data[0:2]))[0]
    y = struct.unpack('<h', bytes(data[2:4]))[0]
    z = struct.unpack('<h', bytes(data[4:6]))[0]
    return x, y, z

while True:
    ax, ay, az = read_accel()
    print(f"Accel X:{ax}, Y:{ay}, Z:{az}")
    time.sleep(0.5)