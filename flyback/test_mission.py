

import asyncio

from mavsdk import System
from mavsdk.mission import (MissionItem, MissionPlan)
from mavsdk.telemetry import FlightMode

initial_latitude = 0
initial_longitude = 0

async def run():
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break





    mission_items = []
    mission_items.append(MissionItem(37.8694111,
                                     138.93994419999999,
                                     3,#altitude
                                     0.5,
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

    await drone.mission.set_return_to_launch_after_mission(False)

    print("-- Uploading mission")
    await drone.mission.upload_mission(mission_plan)

    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break
    """
    async for position in drone.telemetry.position():
        print(position)
        initial_latitude = position.latitude_deg
        initial_longitude = position.longitude_deg
        print(f"latitude: {initial_latitude} longitude: {initial_longitude}")
        break
    """

    print("-- Arming")
    await drone.action.arm()

    print("-- Starting mission")
    await drone.mission.start_mission()

    is_loop = True
    while is_loop:
        #await print_is_mission(drone)
        #await print_flight_mode(drone)
        
        async for flight_mode in drone.telemetry.flight_mode():
            print(f"flight_mode: {flight_mode}")
            if flight_mode == FlightMode.HOLD:
                await drone.action.land()
                await asyncio.sleep(8)
                await drone.action.kill()
                print("mission finished")
                is_loop = False
            break
        
        await asyncio.sleep(1)


if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())
