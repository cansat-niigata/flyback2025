import asyncio
from mavsdk import System

async def run():
    drone = System()
    #await drone.connect(system_address="udp://:14540")
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected!")
            break

    version = await drone.info.get_version()

    print("== Flight Software Version ==")
    print(f"{version.flight_sw_major}.{version.flight_sw_minor}.{version.flight_sw_patch}")
    print(f"Git hash: {version.flight_sw_git_hash}")
    print(f"Vendor version: {version.flight_sw_vendor_major}.{version.flight_sw_vendor_minor}.{version.flight_sw_vendor_patch}")
    print(f"Type: {version.flight_sw_version_type}")

    print("== OS Version ==")
    print(f"{version.os_sw_major}.{version.os_sw_minor}.{version.os_sw_patch}")
    print(f"Git hash: {version.os_sw_git_hash}")

if __name__ == "__main__":
    asyncio.run(run())
