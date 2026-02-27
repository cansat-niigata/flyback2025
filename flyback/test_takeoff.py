#!/usr/bin/env python3

import asyncio

from mavsdk import System


async def run():
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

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
    
    print("-- Arming")
    await drone.action.arm()
    
    await drone.action.set_takeoff_altitude(2)
    print("-- Taking off")
    await drone.action.takeoff()
    
    await asyncio.sleep(10)

    print("-- Landing")
    await drone.action.land()
    await asyncio.sleep(5)
    await drone.action.kill()
    

if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())
