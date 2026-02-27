import RPi.GPIO as GPIO 
import pigpio
import time 

pwm_pin = 19
duty = 2.2 #%
freq = 500

pi = pigpio.pi()
start_flug = False 

def standby(): 
    while start_flug == False: 
        flightpin=GPIO.input(18) 
        if flightpin<1: 
            print("flight pin disconnected") 
            break 
        time.sleep(0.001)

if __name__=="__main__":
    try:
        print('flight pin connectting')
        pi.hardware_PWM(pwm_pin, freq, 0)
        #standby()
        time.sleep(2)
        print("heat nichrome")
        pi.hardware_PWM(pwm_pin, freq, int((duty/100)*1000000))
        time.sleep(6)
        print("cancel nichrome")
        pi.hardware_PWM(pwm_pin, freq, 0)

        pi.stop()

    except KeyboardInterrupt:
        pi.stop() 

