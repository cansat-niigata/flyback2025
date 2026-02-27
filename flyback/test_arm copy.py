#!/usr/bin/env python3

import asyncio

from mavsdk import System

 
import time
import smbus

start_flag = 0
start_timer = 10
sleep = lambda x:time.sleep(x)
gps_now = {"utc": 0, "lat": 0, "lon": 0, }
acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z, magX, magY, magZ, temperature = 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

channel = 1
bus = smbus.SMBus(channel)

def u2s(unsigneddata):
    if unsigneddata & (0x01 << 15):
        return -1 * ((unsigneddata ^ 0xffff) + 1)
    return unsigneddata

def setupicm20948():
    bus.write_i2c_block_data(0x68, 0x06, [0x01])
    sleep(0.1)

    bus.write_i2c_block_data(0x68, 0x0F, [0x02])
    sleep(0.1)
    
    bus.write_i2c_block_data(0x0C,0x31,[0x02])
    sleep(0.1)

def readAccel():
    #readAccel
    global acc_x,acc_y,acc_z,gyro_x,gyro_y,gyro_z
    data =bus.read_i2c_block_data(0x68,0x2D,14)
    acc_x    = (2.0 / 0x8000) * u2s(data[0] << 8 | data[1])
    acc_y    = (2.0 / 0x8000) * u2s(data[2] << 8 | data[3])
    acc_z    = (2.0 / 0x8000) * u2s(data[4] << 8 | data[5])
    gyro_x = (250 / 0x8000) * u2s(data[6]<<8|data[7])
    gyro_y = (250 / 0x8000) * u2s(data[8]<<8|data[9])
    gyro_z = (250 / 0x8000) * u2s(data[10]<<8|data[11])
    temperature = (u2s(data[12] << 8 | data[13])-4040)/340+29.0

def standby():
    global start_flag, start_timer, sequence, gps_landed
    readAccel()
    if start_flag >= start_timer:  # 16 kai renzoku de OK
            sequence = 2
            gps_landed = gps_now.copy()
    elif acc_y < 0.4 and acc_y > -0.4:
        start_flag += 1
        running_countdown = start_timer-start_flag
        print(f'{running_countdown} seconds before running...')
    else:
        start_flag = 0
        print('standby...')
    sleep(0.9)




async def run():
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break
        
    #print("Waiting for drone to have a global position estimate...")
    #async for health in drone.telemetry.health():
    #    if health.is_global_position_ok and health.is_home_position_ok:
    #        print("-- Global position estimate OK")
    #        break    
    
    print("-- Arming")
    await drone.action.arm()

    print("-- Waiting")
    await asyncio.sleep(5)

    print("-- disarming")
    await drone.action.disarm()
    sequence = 3
    
def stop():
    print('STOP')
    
def main():
    global sk, gps_old
    while True:
        try:
            if(sequence == 1):
                standby()
            elif(sequence == 2):
                asyncio.run(run())
            elif(sequence == 3):
                stop()
        except KeyboardInterrupt:
            print('Program STOP....')
            break

if __name__ == "__main__":
    # Run the asyncio loop
    sequence = 1
    main()

