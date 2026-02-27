import smbus
import time

# I2Cアドレスとレジスタ定義
ICM42670P_I2C_ADDR = 0x68  # デフォルトのI2Cアドレス
WHO_AM_I_REG = 0x75       # WHO_AM_Iレジスタ
ACCEL_XOUT_H = 0x1F       # 加速度データの開始レジスタ
GYRO_XOUT_H = 0x25        # ジャイロデータの開始レジスタ

# I2Cバスの初期化
bus = smbus.SMBus(1)  # Raspberry Piでは通常I2Cバス1を使用

def read_register(address, reg, length=1):
    """I2Cレジスタを読み取る"""
    return bus.read_i2c_block_data(address, reg, length)

def initialize_icm42670p():
    """ICM-42670-Pの初期化"""
    who_am_i = read_register(ICM42670P_I2C_ADDR, WHO_AM_I_REG)[0]
    if who_am_i == 0x67:  # WHO_AM_Iの期待値
        print("ICM-42670-Pが正常に検出されました!")
    else:
        print(f"ICM-42670-Pの検出に失敗しました。WHO_AM_I: {hex(who_am_i)}")

def read_accel_data():
    """加速度データを読み取る"""
    data = read_register(ICM42670P_I2C_ADDR, ACCEL_XOUT_H, 6)
    accel_x = (data[0] << 8 | data[1])
    accel_y = (data[2] << 8 | data[3])
    accel_z = (data[4] << 8 | data[5])
    return accel_x, accel_y, accel_z

def read_gyro_data():
    """ジャイロデータを読み取る"""
    data = read_register(ICM42670P_I2C_ADDR, GYRO_XOUT_H, 6)
    gyro_x = (data[0] << 8 | data[1])
    gyro_y = (data[2] << 8 | data[3])
    gyro_z = (data[4] << 8 | data[5])
    return gyro_x, gyro_y, gyro_z

# メイン処理
try:
    initialize_icm42670p()
    while True:
        accel = read_accel_data()
        gyro = read_gyro_data()
        print(f"Accel: X={accel[0]}, Y={accel[1]}, Z={accel[2]}")
        print(f"Gyro: X={gyro[0]}, Y={gyro[1]}, Z={gyro[2]}")
        time.sleep(0.5)
except KeyboardInterrupt:
    print("終了します。")
finally:
    bus.close()

