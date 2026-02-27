#!/usr/bin/env python3

import asyncio
import time
from mavsdk import System


async def run():
    drone = System()
    connection_start_time = time.time()
    await drone.connect(system_address="udp://:14540")
    start_time = time.time()
    connection_end_time = time.time()
    #print('drone.connect Time taken : '+str(connection_end_time-connection_start_time))
    """
    for i in range(5):
        print('wait')
        await asyncio.sleep(1)
    """
    arming_start_time = time.time()
    print("-- Arming")
    await drone.action.arm()
    arming_end_time = time.time()
    end_time = time.time()
    #print('arming Time taken : '+str(arming_end_time-arming_start_time))
    print('Time taken : '+str(end_time-start_time))
    print("-- Waiting")
    await asyncio.sleep(10)

    print("-- disarming")
    await drone.action.disarm()
    

if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())


