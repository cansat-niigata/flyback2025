import smbus
import time

DEVICE_ADDRESS = 0x76  # SDO=GNDなら0x76
bus = smbus.SMBus(1)

# レジスタ
CHIP_ID_REG = 0x00
RESET_REG = 0x7E
STATUS_REG = 0x03
PWR_CTRL_REG = 0x1B
PRESS_MSB = 0x04  # 気圧データ開始
TEMP_MSB = 0x07   # 温度データ開始

# 1. チップID確認
chip_id = bus.read_byte_data(DEVICE_ADDRESS, CHIP_ID_REG)
if chip_id != 0x60:
    raise RuntimeError(f"Unexpected Chip ID: {chip_id}")
print(f"Chip ID: {hex(chip_id)}")

# 2. ソフトリセット
bus.write_byte_data(DEVICE_ADDRESS, RESET_REG, 0xB6)
time.sleep(0.01)

# 3. PWR_CTRL設定 (気圧ON, 温度ON, Normal mode)
bus.write_byte_data(DEVICE_ADDRESS, PWR_CTRL_REG, 0x33)

# 4. データ読み取りループ
while True:
    # STATUSでデータ準備確認 (bit5 or bit6)
    status = bus.read_byte_data(DEVICE_ADDRESS, STATUS_REG)
    if status & 0x60:  # データ準備完了
        data = bus.read_i2c_block_data(DEVICE_ADDRESS, PRESS_MSB, 6)
        raw_press = (data[2] << 16 | data[1] << 8 | data[0]) >> 4
        raw_temp = (data[5] << 16 | data[4] << 8 | data[3]) >> 4

        print(data)
        #print(f"Raw Pressure: {raw_press}, Raw Temp: {raw_temp}")
    else:
        print("Waiting for data...")

    time.sleep(0.5)

