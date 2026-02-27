#!/usr/bin/env python3
import time
from pymavlink import mavutil

def connect_drone(connection_string='udp:127.0.0.1:14550'):
    """
    指定した接続先でフライトコントローラー（またはSITL）へ接続し、
    ハートビート受信を待って接続完了を確認する。
    """
    master = mavutil.mavlink_connection(connection_string, source_system=1)
    print("ハートビート待機中...")
    master.wait_heartbeat()
    print("接続完了: System %u, Component %u" % (master.target_system, master.target_component))
    return master

def arm_drone(master):
    """
    ドローンにアームコマンドを発行する。
    """
    print("ドローンにアーム指令を送信...")
    master.mav.command_long_send(
        master.target_system,           # ターゲットシステム
        master.target_component,        # ターゲットコンポーネント
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,  # アーム/ディスアームコマンド
        0,                              # confirmation
        1,                              # 1: アーム, 0: ディスアーム
        0, 0, 0, 0, 0, 0                # その他のパラメータは0
    )
    # コマンド受信確認
    ack = master.recv_match(type="COMMAND_ACK", blocking=True)
    print("アームACK:", ack)

def takeoff(master, altitude=10):
    """
    指定された高度(単位はメートル)へのテイクオフをコマンド送信する。
    """
    print("テイクオフ開始...")
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,  # テイクオフコマンド
        0,              # confirmation
        0, 0, 0, 0,     # パラメータ1～4（使用しないため0）
        0, 0,           # 緯度、経度(使用しない場合は0)
        altitude        # 高度（相対高度）
    )
    ack = master.recv_match(type="COMMAND_ACK", blocking=True)
    print("テイクオフACK:", ack)

def goto_position(master, lat, lon, alt):
    """
    指定した緯度、経度、相対高度へ移動するコマンドを送信する。
    ※ この例では位置指令（SET_POSITION_TARGET_GLOBAL_INT）を用いています。
    """
    # 自律飛行（GUIDED）モードに切替え（フライトモードは利用するシステムによって異なります）
    master.set_mode("GUIDED")
    print("GUIDEDモードに切替中...")
    time.sleep(2)
    
    # 緯度・経度は [°] を 1e7 倍（整数化）する必要がある
    target_lat  = int(lat * 1e7)
    target_lon  = int(lon * 1e7)
    print(f"指定位置へ移動: 緯度={lat}, 経度={lon}, 高度={alt}")

    # SET_POSITION_TARGET_GLOBAL_INT メッセージの type_mask で速度などを無視
    master.mav.set_position_target_global_int_send(
        int(time.time() * 1e6),                # タイムスタンプ (マイクロ秒)
        master.target_system,                  # ターゲットシステム
        master.target_component,               # ターゲットコンポーネント
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,  # 相対高度フレーム
        0b0000111111000111,                    # type_mask : 位置のみ有効に (速度・加速度は無視)
        target_lat,                            # 緯度 [1e7度]
        target_lon,                            # 経度 [1e7度]
        alt,                                   # 高度 [m] （相対高度）
        0, 0, 0,                               # vx, vy, vz (使用しない)
        0, 0, 0,                               # ax, ay, az (使用しない)
        0, 0                                   # ヨー, ヨー速度 (使用しない)
    )
    # 移動中は少しホバリング（シンプルな例として指定秒間sleep）
    time.sleep(10)

def land(master):
    """
    ランディングコマンドを送信する。
    """
    print("ランディング開始...")
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_LAND,   # ランド（着陸）コマンド
        0,
        0, 0, 0, 0, 0, 0, 0                  # パラメータ群（詳細は仕様に依存）
    )
    ack = master.recv_match(type="COMMAND_ACK", blocking=True)
    print("ランディングACK:", ack)

def main():
    # 接続文字列は環境に応じて変更してください（例：UDP, シリアルポートなど）
    master = connect_drone(connection_string='udp:127.0.0.1:14550')
    
    # アーム（モーター始動）
    arm_drone(master)
    time.sleep(2)
    
    # テイクオフ (10mの高度へ)
    takeoff(master, altitude=10)
    time.sleep(5)
    
    # 移動：例として、特定の緯度・経度に移動
    # ※ ここで指定している座標は PX4 SITL のサンプル座標例です。
    target_lat = 47.397742    # 例: 緯度
    target_lon = 8.545594     # 例: 経度
    goto_position(master, target_lat, target_lon, 10)
    
    # 着陸
    land(master)
    
    print("ミッション完了。")

if __name__ == "__main__":
    main()