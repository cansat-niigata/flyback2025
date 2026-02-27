import RPi.GPIO as GPIO 
import time 

GPIO.setmode(GPIO.BCM) 
GPIO.setup(18,GPIO.IN) 
GPIO.setup(13,GPIO.OUT) 
start_flug = False 

def standby(): 
    while start_flug == False: 
        flightpin=GPIO.input(18) 
        if flightpin<1: 
            print("flight pin disconnected") 
            break 
        time.sleep(0.001)

if __name__=="__main__":
    print('flight pin connectting')
    GPIO.output(13,GPIO.LOW)
    #standby() 
    print("heat nichrome")
    GPIO.output(13,GPIO.HIGH)
    time.sleep(5)
    print("cancel nichrome")
    GPIO.output(13,GPIO.LOW)
    GPIO.cleanup()
