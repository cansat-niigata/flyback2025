#!/usr/bin/env python3

import asyncio

from mavsdk import System


async def run():
    drone = System()
    #await drone.connect(system_address="serial:///dev/ttyAMA0:57600")
    await drone.connect(system_address="udp://192.168.11.57:14540")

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
    

if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())

