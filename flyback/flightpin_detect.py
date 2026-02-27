import RPi.GPIO as GPIO 
import time 

GPIO.setmode(GPIO.BCM) 
GPIO.setup(18,GPIO.IN) 

start_flug = False 

def standby(): 
    while start_flug == False: 
        flightpin=GPIO.input(18) 
        print(flightpin) 
        if flightpin<1: 
            print("open") 
            break
if __name__=="__main__": 
#    GPIO.output(17,GPIO.LOW)
    standby() 
#    print("heat nichrome")
#    time.sleep(5)
#    print("cancel nichrome")
#    GPIO.output(17,GPIO.LOW)
#    print('flight pin disconnected') 
    GPIO.cleanup()
