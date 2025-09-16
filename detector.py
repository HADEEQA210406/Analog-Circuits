from machine import Pin, I2C
from time import sleep, ticks_ms, ticks_diff
import utime
from i2c_lcd import I2cLcd

ir_sensor = Pin(34, Pin.IN)       
trig = Pin(5, Pin.OUT)            
echo = Pin(18, Pin.IN)            

led_green = Pin(12, Pin.OUT)
led_yellow = Pin(14, Pin.OUT)
led_red = Pin(27, Pin.OUT)
buzzer = Pin(26, Pin.OUT)
button = Pin(35, Pin.IN, Pin.PULL_DOWN)

# LCD (16x2 I2C)
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)   # Address 0x27 (change if needed)

def measure_distance():
    """Measure distance using HC-SR04 ultrasonic"""
    trig.value(0)
    sleep(0.000002)
    trig.value(1)
    sleep(0.00001)
    trig.value(0)

    while echo.value() == 0:
        start = utime.ticks_us()
    while echo.value() == 1:
        end = utime.ticks_us()

    duration = end - start
    distance = (duration / 2) / 29.1   # cm
    return distance

def classify_speed(speed):
    """Classify based on threshold"""
    if speed < 2:   # m/s
        return "Walking"
    else:
        return "Running"

def indicators(speed):
    """Set LED & buzzer based on speed"""
    if speed < 2:  # Walking
        led_green.value(1)
        led_yellow.value(0)
        led_red.value(0)
        buzzer.value(0)
    elif 2 <= speed < 4:  # Jogging
        led_green.value(0)
        led_yellow.value(1)
        led_red.value(0)
        buzzer.value(0)
    else:  # Sprinting
        led_green.value(0)
        led_yellow.value(0)
        led_red.value(1)
        buzzer.value(1)

print("System Ready...")
lcd.clear()
lcd.putstr("Speed Detector")
sleep(2)

while True:
    if button.value() == 1:   
        print("Measuring...")

        # Measure distance twice to estimate speed
        d1 = measure_distance()
        t1 = ticks_ms()
        sleep(0.5)
        d2 = measure_distance()
        t2 = ticks_ms()

        dt = ticks_diff(t2, t1) / 1000  # sec
        speed = abs(d2 - d1) / dt / 100   # m/s (approx, since distance in cm)

        status = classify_speed(speed)
        print("Speed:", round(speed, 2), "m/s", "|", status)

        # Display on LCD
        lcd.clear()
        lcd.putstr("Spd:{:.2f} m/s".format(speed))
        lcd.move_to(0, 1)
        lcd.putstr("Mode: {}".format(status))

        # Set indicators
        indicators(speed)

        sleep(1)

    else:
        # Idle mode → all OFF
        led_green.value(0)
        led_yellow.value(0)
        led_red.value(0)
        buzzer.value(0)
