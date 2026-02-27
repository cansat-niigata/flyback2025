import asyncio
from mavsdk import System

async def run():
    drone = System()
    # 接続先のシリアルポートとボーレートを指定
    print( "FCへ接続")
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")
    #await drone.connect(system_address="udp://:14540")
    
    print( "接続確認")
    # 接続確認
    async for state in drone.core.connection_state():
        print(state)
        if state.is_connected:
            print("フライトコントローラーに接続しました！")
            break


if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())