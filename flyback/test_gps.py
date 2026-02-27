#!/usr/bin/env python3

import asyncio

from mavsdk import System
from mavsdk.mission import (MissionItem, MissionPlan)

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

    async for position in drone.telemetry.position():
        print(position)
        initial_latitude = position.latitude_deg
        initial_longitude = position.longitude_deg
        print(f"latitude: {initial_latitude} longitude: {initial_longitude}")
        break

if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())

