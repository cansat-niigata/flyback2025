import smbus 
import time
import datetime 
timedata = datetime.datetime.now() 
filename = 'log_box/sample_'+timedata.strftime('%Y%m%d_%H%M%S') + '.csv' 
file = open(filename, 'a', encoding='UTF-8') 


channel = 1 
bus = smbus.SMBus(channel)
now = 0

start_time = 0.0

def define_time_now():
    global now
    now = time.time()

def u2s(unsigneddata): 
    if unsigneddata & (0x01 << 15) :  
        return -1 * ((unsigneddata ^ 0xffff) + 1) 
    return unsigneddata 
def setupicm42670():
    bus.write_byte_data(0x68, 0x1F, 0x0F)
    time.sleep(0.1)
    bus.write_byte_data(0x68, 0x07, 0x00)
    time.sleep(0.1)
    #bus.write_i2c_block_data(0x68, 0x06, [0x01]) 
    #time.sleep(0.1) 
    #bus.write_i2c_block_data(0x68, 0x0F, [0x02]) 
    #time.sleep(0.1) 
    #bus.write_i2c_block_data(0x0C,0x31,[0x02]) 
    #time.sleep(0.1) 
     
def readAccel(): 
    #readAccel 
    global acc_x,acc_y,acc_z
    global data
    data=bus.read_i2c_block_data(0x68,0x0B,6) 
    acc_x    = (16.0 / 0x8000) * u2s(data[0] << 8 | data[1]) 
    acc_y    = (16.0 / 0x8000) * u2s(data[2] << 8 | data[3]) 
    acc_z    = (16.0 / 0x8000) * u2s(data[4] << 8 | data[5]) 
    
#def readGyro():
    #global gyro_x,gyro_y,gyro_z 
    #data =bus.read_i2c_block_data(0x68,0x25,)
    #gyro_x = (250 / 0x8000) * u2s(data[6]<<8|data[7]) 
    #gyro_y = (250 / 0x8000) * u2s(data[8]<<8|data[9]) 
    #gyro_z = (250 / 0x8000) * u2s(data[10]<<8|data[11]) 
    #temperature = (u2s(data[12] << 8 | data[13])-4040)/340+29.0 
 
#def readCompass(): 
    #readCompass 
    #global magX, magY, magZ 
    #st1=bus.read_i2c_block_data(0x0C,0x10,1) 
    #if(st1[0] & 0x01)==0x01: 
        #data =bus.read_i2c_block_data(0x0C,0x11,8) 
        #st2=data[7] 
        #if(st2 & 0x08)!=0x08: 
            #magX = (4912/0x8000)*u2s(data[1]<<8|data[0]) 
            #magY = (4912/0x8000)*u2s(data[3]<<8|data[2]) 
            #magZ = (4912/0x8000)*u2s(data[5]<<8|data[4]) 
 
def setlog():
    file.write("time"+",")
    file.write("acc_x"+",")
    file.write("acc_y"+",")
    file.write("acc_z"+",")
    file.write("\r")
    file.flush()
def writelog():
    global start_time
    file.write(str(time.perf_counter())+",")
    file.write(str(acc_x)+",")
    file.write(str(acc_y)+",")
    file.write(str(acc_z)+",")
    file.write("\n")
    file.flush()

def main():
    
    print(bus.read_i2c_block_data(0x68,117,1))
    print(bus.read_i2c_block_data(0x68,31,1))
    
    setupicm42670() 
     
    #print('|acc_X,| acc_Y,| acc_Z,| gyro_x,| gyro_y,| gyro_z,|') 
    global start_time
    start_time = time.perf_counter()
    try: 
        while True: 
            define_time_now()
            readAccel()
            #readGyro()
            #readCompass() 
            acc_total=(acc_x**2+acc_y**2+acc_z**2)**(1/2)
            #print('|{0:.7f},|{1:.7f},|{2:.7f},|{3:.7f},|{4:.7f},|'.format((time.perf_counter()),acc_x,acc_y,acc_z,acc_total)) 
            #print(data)
            print(f'{acc_x},{ acc_y}, {acc_z}')
            time.sleep(0.5)
            writelog()
    except KeyboardInterrupt: 
            pass 
 
if __name__ == "__main__": 
    setlog()
    main() 
