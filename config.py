"""Settings for the Smart Vending Machine.
Secrets (like your UPI ID) are read from environment variables,
so they are never uploaded to GitHub."""
import os

DB_FILE = "vending.db"

# Your merchant UPI ID. Set it before running:
#   Linux/Mac:  export UPI_ID="yourname@bank"
#   Windows:    set UPI_ID=yourname@bank
UPI_ID = os.environ.get("UPI_ID", "yourupi@bank")
PAYEE_NAME = "Smart Vending Machine"

# Raspberry Pi pin (BCM numbering) that drives the dispensing motor
MOTOR_PIN = 18
