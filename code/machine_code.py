#!/usr/bin/env python3
"""
Smart Vending Machine (RFID + Cart + UPI QR Payment)
Author: Sowmya (ECE)
Original terminal version, runs on Raspberry Pi.
Features:
- Show available items
- Add multiple items to cart
- Generate total bill
- Generate UPI QR code for payment
- Dispense after payment and update DB
"""

import sqlite3
import time
import qrcode
import RPi.GPIO as GPIO
from datetime import datetime
from pirc522 import RFID

# GPIO pins
MOTOR_PIN = 18
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(MOTOR_PIN, GPIO.OUT)
motor = GPIO.PWM(MOTOR_PIN, 50)
motor.start(0)

# SQLite database
DB = "vending_cart.db"


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS items (
            item_id INTEGER PRIMARY KEY,
            name TEXT,
            price REAL,
            stock INTEGER
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            total REAL,
            timestamp TEXT
        )
    ''')
    cur.execute("SELECT COUNT(*) FROM items")
    if cur.fetchone()[0] == 0:
        stock = [
            (1, 'Chocolate Bar', 20, 10),
            (2, 'Chips Packet', 30, 8),
            (3, 'Juice Cup', 25, 6),
            (4, 'Biscuits', 15, 15)
        ]
        cur.executemany("INSERT INTO items VALUES (?,?,?,?)", stock)
    conn.commit()
    conn.close()


# RFID initialisation
rdr = RFID()


def read_rfid():
    rdr.wait_for_tag()
    (error, tag_type) = rdr.request()
    if not error:
        (error, uid) = rdr.anticoll()
        if not error:
            return ''.join(format(x, '02X') for x in uid)
    return None


# Generate UPI QR
def generate_upi_qr(amount):
    upi_id = "yourupi@bank"  # replace with real merchant UPI ID
    upi_url = f"upi://pay?pa={upi_id}&pn=Vending+Machine&am={amount}&cu=INR"
    qr = qrcode.make(upi_url)
    qr.save("payment_qr.png")
    print("\nScan QR to Pay:")
    print("=> payment_qr.png (open or display on screen)")


# Dispense items
def dispense():
    print("Dispensing items...")
    motor.ChangeDutyCycle(60)   # rotate
    time.sleep(1.5)
    motor.ChangeDutyCycle(0)


# MAIN vending workflow
def vending_machine():
    init_db()
    print("Tap RFID card to start")
    uid = read_rfid()
    print("RFID detected:", uid)

    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    invoice = []
    total_bill = 0

    while True:
        print("\n-----------------------------")
        cur.execute("SELECT * FROM items")
        for r in cur.fetchall():
            print(f"{r[0]}. {r[1]} - Rs.{r[2]} (Stock: {r[3]})")
        print("0. Proceed to Checkout")
        print("-----------------------------")

        item_id = int(input("Enter item ID to add to cart: "))
        if item_id == 0:
            break

        cur.execute("SELECT * FROM items WHERE item_id=?", (item_id,))
        item = cur.fetchone()
        if not item:
            print("Invalid item")
            continue
        if item[3] <= 0:
            print("Out of stock")
            continue

        invoice.append(item[1])
        total_bill += item[2]
        cur.execute("UPDATE items SET stock = stock - 1 WHERE item_id=?", (item_id,))
        conn.commit()
        print(f"{item[1]} added to cart")

    print("\nYour Cart:", invoice)
    print("Total Bill: Rs.", total_bill)

    if total_bill == 0:
        print("Cart empty. Exiting...")
        return

    generate_upi_qr(total_bill)
    input("\nAfter payment, press Enter to continue...")   # demo step, no automatic check

    dispense()
    cur.execute("INSERT INTO transactions (user, total, timestamp) VALUES (?,?,?)",
                (uid, total_bill, datetime.now().isoformat()))
    conn.commit()
    conn.close()

    print("Transaction successful. Thank you!")
    time.sleep(1)


# Program loop
try:
    while True:
        vending_machine()
except KeyboardInterrupt:
    GPIO.cleanup()
    motor.stop()
