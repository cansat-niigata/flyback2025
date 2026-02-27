import time
from distance import vincenty_inverse
import micropyGPS
import serial
import smbus

import asyncio

from mavsdk import System
from mavsdk.mission import (MissionItem, MissionPlan)

sleep = lambda x:time.sleep(x)
gps = micropyGPS.MicropyGPS(9, 'dd')
channel = 1
bus = smbus.SMBus(channel)
goal_lat, goal_lon = 37.8657995, 138.93885083333333
gps_now = {"utc": 0, "lat": 0, "lon": 0, }
gps_old = {"utc": 0, "lat": 0, "lon": 0, }
start_flag = 0
start_timer = 16
sk = 0
sequence = 0

#GPS
def readgps():
    global goal_lat, goal_lon, goal_inf, run_inf, gps_now, gps_old, sk_gps, course_to_goal, distance_to_goal, distance_running

    lt = 0.0
    ln = 0.0

    sk_gps = sk_gps+1

    
    while True:
        sentence = s.readline().decode('utf-8', errors='replace')
        if sentence[0] != '$':
            continue
        else:
            for x in sentence:
                gps.update(x)
            break
    utc = gps.timestamp[0] if gps.timestamp[0] < 24 else gps.timestamp[0] - 24
    lt += gps.latitude[0]
    ln += gps.longitude[0]
    gps_now = {"utc": "%2d:%02d:%04.1f" % (utc, gps.timestamp[1], gps.timestamp[2]),
               "lat": lt,
               "lon": ln}

    goal_inf = vincenty_inverse(
        gps_now["lat"], gps_now["lon"], goal_lat, goal_lon)
    if sk_gps >= 2:
        run_inf = vincenty_inverse(
            gps_now["lat"], gps_now["lon"], gps_old["lat"], gps_old["lon"])

    distance_to_goal = goal_inf["distance"]
    course_to_goal = goal_inf["azimuth"]
    if sk_gps >= 2:
        distance_running = run_inf["distance"]


def u2s(unsigneddata):
    if unsigneddata & (0x01 << 15):
        return -1 * ((unsigneddata ^ 0xffff) + 1)
    return unsigneddata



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
        if (gps_now["lat"]+gps_now["lon"]) == 0:  # gps ga kitenai toki
            print('no gps update.')
        else:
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


async def print_status_text(drone):
    try:
        async for status_text in drone.telemetry.status_text():
            print(f"Status: {status_text.type}: {status_text.text}")
    except asyncio.CancelledError:
        return


def calibration():
    drone = System()
    drone.connect(system_address="udp://:14540")

    print("-- Starting gyroscope calibration")
    for progress_data in drone.calibration.calibrate_gyro():
        print(progress_data)
    print("-- Gyroscope calibration finished")

    print("-- Starting accelerometer calibration")
    for progress_data in drone.calibration.calibrate_accelerometer():
        print(progress_data)
    print("-- Accelerometer calibration finished")

    print("-- Starting magnetometer calibration")
    for progress_data in drone.calibration.calibrate_magnetometer():
        print(progress_data)
    print("-- Magnetometer calibration finished")

    print("-- Starting board level horizon calibration")
    for progress_data in drone.calibration.calibrate_level_horizon():
        print(progress_data)
    print("-- Board level calibration finished")
    sequence = 3

async def run():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    status_text_task = asyncio.ensure_future(print_status_text(drone))


    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break

    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
         if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break


    print_mission_progress_task = asyncio.ensure_future(
        print_mission_progress(drone))

    running_tasks = [print_mission_progress_task]
    termination_task = asyncio.ensure_future(
        observe_is_in_air(drone, running_tasks))




    mission_items = []
    mission_items.append(MissionItem(47.398039859999997,
                                     8.5455725400000002,
                                     25,
                                     10,
                                     True,
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.CameraAction.NONE,
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.VehicleAction.NONE))
    mission_items.append(MissionItem(47.398036222362471,
                                     8.5450146439425509,
                                     25,
                                     10,
                                     True,
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.CameraAction.NONE,
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.VehicleAction.NONE))
    mission_items.append(MissionItem(47.397825620791885,
                                     8.5450092830163271,
                                     25,
                                     10,
                                     True,
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.CameraAction.NONE,
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.VehicleAction.NONE))

    mission_plan = MissionPlan(mission_items)

    await drone.mission.set_return_to_launch_after_mission(True)

    print("-- Uploading mission")
    await drone.mission.upload_mission(mission_plan)

    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break

    print("-- Arming")
    await drone.action.arm()

    print("-- Taking off")
    await drone.action.takeoff()

    print("-- Starting mission")
    await drone.mission.start_mission()

    await termination_task
    sequence = 4


async def print_mission_progress(drone):
    async for mission_progress in drone.mission.mission_progress():
        print(f"Mission progress: "
              f"{mission_progress.current}/"
              f"{mission_progress.total}")


async def observe_is_in_air(drone, running_tasks):
    """ Monitors whether the drone is flying or not and
    returns after landing """

    was_in_air = False

    async for is_in_air in drone.telemetry.in_air():
        if is_in_air:
            was_in_air = is_in_air

        if was_in_air and not is_in_air:
            for task in running_tasks:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            await asyncio.get_event_loop().shutdown_asyncgens()

            return

def goal():
    print("GOAL")
    print("-- Landing")
    drone = System()
    drone.connect(system_address="udp://:14540")

    drone.action.land()
    status_text_task = asyncio.ensure_future(print_status_text(drone))

    status_text_task.cancel()


def error():
    print("ERROR")
    print("-- Landing")
    drone = System()
    drone.connect(system_address="udp://:14540")

    drone.action.land()
    status_text_task = asyncio.ensure_future(print_status_text(drone))

    status_text_task.cancel()


def main():
        global sk, gps_old
        while True:
            try:
                sk += 1
                readgps()
                if(sequence == 1):
                    standby()
                elif(sequence == 2):#kitai open sequence
                    calibration()
                elif(sequence == 3):
                    asyncio.run(run())
                elif(sequence == 4):
                    goal()
                else:
                    error()
            except KeyboardInterrupt:
                    error()

if __name__ == "__main__":
    # Run the asyncio loop
    sequence = 1
    s = serial.Serial('/dev/serial0', 9600, timeout=10)
    main()