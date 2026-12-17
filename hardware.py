"""Motor control for dispensing.
On a Raspberry Pi it drives the real GPIO pin.
On a laptop (no RPi.GPIO library) it only prints a message,
so the web app can still be developed and tested."""
import time
from config import MOTOR_PIN

try:
    import RPi.GPIO as GPIO
    ON_PI = True
except (ImportError, RuntimeError):
    ON_PI = False

_motor = None


def _setup():
    global _motor
    if ON_PI and _motor is None:
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(MOTOR_PIN, GPIO.OUT)
        _motor = GPIO.PWM(MOTOR_PIN, 50)   # 50 Hz signal
        _motor.start(0)


def dispense():
    """Turn the motor for 1.5 seconds to push the item out."""
    if not ON_PI:
        print("[hardware] No Raspberry Pi found: dispense skipped.")
        return False
    _setup()
    _motor.ChangeDutyCycle(60)
    time.sleep(1.5)
    _motor.ChangeDutyCycle(0)
    return True
