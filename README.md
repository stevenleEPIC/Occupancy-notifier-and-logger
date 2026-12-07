# Technical Overview
This project brings Python and Raspberry Pi to create a motion sensor that will notify and log the trigger of the motion sensor.

# Building the Circuit

## List of Materials
- (1) Raspberry Pi (requires wifi or ethernet if you want to use remote notifcation)
- (1) T-Cobbler
- (1) Breadboard
- M to F jumper wires
- M to M jumper wires
- HC-SR501 PIR sensor
- (1) RGB LED
- (3) 130Ω (ohm) resistor
- (1) keystudio digital button

## Wiring your Circuits
You'll want to do all of your wiring on your breadboard first, then extend the length of the wire of your circuit as needed.
### HC-SR501 PIR Sensor
![HC-SR501 PIR Layout](https://github.com/stevenleEPIC/Occupancy-notifier-and-logger/blob/main/PIR%20pinout.png)

[Original Image Source](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTIDc2tu6u0T7_7jJ1gvWvLJpmD0ajijG4u2iL2O8j9LBnQsjGGUsSryVQ&s=10)
- GND -> GND
- OUT -> GPIO 18
- VCC -> 5V
### RGB LED
![RGB LED Layout](https://github.com/stevenleEPIC/Occupancy-notifier-and-logger/blob/main/RGB%20pinout.png)

[Original Image Source](https://projects.arduinocontent.cc/a402677b-ba8b-4441-a052-cda5b140852b.png)
- RED -> GPIO 16
- GREEN -> GPIO 20
- BLUE -> GPIO 21
- Anthode/Cathode -> GND
### Keystudio Digital Button
![Keystudio Digital Button Pinout](https://github.com/stevenleEPIC/Occupancy-notifier-and-logger/blob/main/button%20pinout.png)

[Original Image Source](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQtQU_T-0uAc4_TL0CqnjQAfCbv6t5RroNlT1Kv-4a4Qg&s=10)
- S -> GPIO 12
- G -> GND
# How to install and run the program
Create a program called `notify.py`, then copy and paste the code into the file. You will need to edit the `TODO`s
```python
# all module imports
import subprocess
from datetime import date
import time
from signal import pause
from gpiozero import MotionSensor, PWMLED, Button 

mode=1 # TODO: your default mode on first startup [1-3]
remote=False # TODO: True = remote & local notifcation, False = local notification only
mac_user = "{username}" # TODO: change {user} to your macbook's username
mac_host = "{hostname}" # TODO: change {host} to your macbook's hostname

# set wiring at GPIO, check github for wiring.

# RGB LEDs for mode selection/alert
red=PWMLED(16) # red= mode 3, on, logs motion triggers to a csv file on the pi
green=PWMLED(20) # green= mode 1, off, bypasses desktop notification and will not log motion triggers
blue=PWMLED(21) # blue= mode 2, on, only send desktop notification to macbook
# button to toggle between modes
bmode=Button(12, bounce_time=0.05) 
# motion sensor, feel free wire more motion sensors to the pi as it is already set for you
pir1=MotionSensor(18) # zone 1

red.on()
green.on()
blue.on()

with open("mlog.csv", "a") as l:
        l.write(str(time.strftime("%H:%M:%S")) + "," + str(date.today()) + "," + "start/tamper" + "\n")


# FLASH YO LIGHTS
def pulse():
    p=0
    while p<10:
        blue.value=0.05
        green.value=0.25
        red.value=0.25
        time.sleep(0.1)
        blue.off()
        green.off()
        red.off()
        time.sleep(0.1)
        p+=1

# mode 2: flashes lights and sends notification to macbook
def triggeralert():
    # remote notifcation 
    global mac_user
    global mac_host 

    # The AppleScript command to run on the Mac
    message = 'osascript -e \'display notification "Motion Detected." with title "Motion Notifier" sound name "Glass"\''

    # Combine into a list for subprocess
    command = ["ssh", f"{mac_user}@{mac_host}", message]
    if remote==True:
        print("notified.")
        try:
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=5
            )
            print("sent.")
        except subprocess.CalledProcessError as e:
            print("SSH failed:", e.stderr)
        except subprocess.TimeoutExpired:
            print("Connection to Mac timed out.")
    else:
        print("remote notification disabled. set remote=True in text editor to enable.")
            
    pulse()
    repeat()

# mode 3: logs in csv
def triggerlog():
    print("logged.")
    with open("mlog.csv", "a") as l:
        l.write(str(time.strftime("%H:%M:%S")) + "," + str(date.today()) + "," + "motion" + "\n")
    red.on()
    time.sleep(.02)
    red.off()
    repeat()

def motion():
    global mode
    zone=1
    print("triggered at " + time.strftime("%H:%M:%S"))
    if mode==1:
        green.on()
        time.sleep(.01)
        green.off()
        repeat()
    if mode==2:
        triggeralert()
    if mode==3:
        triggerlog()
    return zone

def mode_selector():
    global mode
    mode+=1
    if mode>3:
        mode=1
    if mode==1:
        print("mode 1")
        blue.off()
        green.off()
        green.on()
    elif mode==2:
        print("mode 2")
        blue.on()
        green.off()
        red.off()
    elif mode==3:
        print("mode 3")
        blue.off()
        green.off()
        red.on()
    repeat()
    time.sleep

def repeat():
    global mode
    pir1.when_motion=motion
    bmode.when_pressed=mode_selector
    time.sleep(1)
    red.off()
    green.off()
    blue.off()

repeat()
pause()
```
### Set up remote notification (Optional, MacOS Only)
To setup a remote notifcation you'll need to enable Remote login.

**(System Settings -> General -> Sharing -> Remote Login)**

In the terminal of your Raspberry Pi, you'll need to use this command to send notifcation without needing the password to send a notification.
```
ssh-keygen -t ed25519 -C {user}@{hostname}
```
On your code of your Raspberry Pi, change the the following variables as shown below, 

```python
remote=False # TODO: True = remote & local notifcation, False = local notification only
mac_user = "{username}" # TODO: change {user} to your macbook's username
mac_host = "{hostname}" # TODO: change {host} to your macbook's hostname
```


## Schedule a cron job
To setup the program when the Pi starts up, the cron job needs to be scheduled.
In the terminal of your Pi run these following commands to open the crontab for editing.
```
crontab -e
```
scroll all the way to the bottom of the text file and paste the following command:
```
@reboot /path/to/python3 -c /path/to/notify.py
```

## What does the code do?
At the start, the code starts by logging power failure in csv file and lighting up all of the RGBs for a few seconds, then it will wait for input signal from a button for motion trigger.
- button: this is your mode selector between modes 1-3
- motion sensor: this will trigger under these following modes:
    - off(mode 1): only blinks green once when a motion detector is triggered
    - on(mode 2): pulses the lights and sends the notifcation to your macbook
    - away (mode 3): blinks red onces and logs in `mlog.csv` the time and date of the trigger.

The code will continously keep waiting for the motion signal. 
# Helpful Resources

## Demonstration
![Demonstration](https://github.com/stevenleEPIC/Occupancy-notifier-and-logger/blob/main/Demonstration.mp4)
## Sources
- https://docs.python.org/3/library/datetime.html#time-objects
- https://gpiozero.readthedocs.io/en/stable/recipes.html#motion-sensor