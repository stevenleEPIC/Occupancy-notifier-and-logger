# all module imports
import subprocess
from datetime import date
import time
from signal import pause
from gpiozero import MotionSensor, PWMLED, Button 

mode=1 # TODO: your default mode on first startup [1-3]
remote=True # TODO: True = remote & local notifcation, False = local notification only
mac_user = "stevenle" # TODO: change {user} to your macbook's username
mac_host = "stevenle-mbp.local" # TODO: change {host} to your macbook's hostname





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