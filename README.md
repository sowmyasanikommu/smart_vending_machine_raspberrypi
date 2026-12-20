# 🛒 Smart Vending Machine with UPI QR Payment Using Raspberry Pi

A cashless vending machine built with a Raspberry Pi, a Flask web application and a SQLite database. The user selects items on a web page, sees the total bill, and pays by scanning a UPI QR code. After the payment is confirmed, the program updates the stock, saves the sale and runs a motor to dispense the items.

## 📌 Table of Contents
- [Project Overview](#-project-overview)
- [Objectives](#-objectives)
- [Features](#-features)
- [Hardware Components](#-hardware-components)
- [Software Requirements](#-software-requirements)
- [System Architecture](#-system-architecture)
- [Circuit and Pin Configuration](#-circuit-and-pin-configuration)
- [Working Principle](#-working-principle)
- [Algorithm](#-algorithm)
- [Project Workflow](#-project-workflow)
- [Installation and Setup](#-installation-and-setup)
- [How to Run](#-how-to-run)
- [Code Explanation](#-code-explanation)
- [Testing and Results](#-testing-and-results)
- [Screenshots](#-screenshots)
- [Safety and Implementation Notes](#-safety-and-implementation-notes)
- [Applications](#-applications)
- [Advantages and Limitations](#-advantages-and-limitations)
- [Future Enhancements](#-future-enhancements)
- [Repository Structure](#-repository-structure)
- [Learning Outcomes](#-learning-outcomes)
- [References](#-references)
- [Author](#-author)
- [License](#-license)

## 📖 Project Overview
The Smart Vending Machine is an embedded systems project that combines a Raspberry Pi, a web application and digital payment. It was developed as part of internship project work (report section 4.8, Fig 4.9).

The Raspberry Pi runs a Flask web server. The page shows each item with its price and the stock available. The user adds items to a cart, and the cart shows the count, the subtotal and the total bill.

When the user presses **Proceed to Payment**, the program builds a UPI payment link for the exact total and shows it as a QR code. The user pays with PhonePe, GPay, Paytm or any other UPI app, then presses **I have paid**.

The program then reduces the stock, saves the sale in the database and runs a motor through GPIO18 to dispense the items.

An original terminal version of the project, which used an RC522 RFID card reader to identify the user, is kept in `code/machine_code.py`. The full project report is available in the `report/` folder.

> **Payment note:** a UPI QR code only sends money. It does not tell the program that the money has arrived. In this project the **I have paid** button is a demonstration step, and the payment is **not** checked with the bank. See [Future Enhancements](#-future-enhancements).

## 🎯 Objectives
- Show the available items with their price and stock on a web page.
- Let the user add several items to a cart and see the total bill.
- Generate a UPI QR code for the exact bill amount.
- Save each sale in a database and reduce the stock only after payment is confirmed.
- Dispense the items by running a motor from the Raspberry Pi.
- Practise Python, Flask, SQLite and Raspberry Pi GPIO programming.

## ✨ Features
- **Web interface:** items table, cart and total bill in any browser on the same network.
- **Cart with stock check:** the cart cannot hold more units than the stock.
- **UPI QR payment:** QR code created for the exact amount using a standard UPI link.
- **Safe stock update:** stock is reduced and the sale is saved only after the user confirms payment.
- **Sales record:** every sale is saved with the items, the total and the time.
- **Motor dispensing:** the Raspberry Pi runs a motor on GPIO18 through a motor driver.
- **Laptop testing mode:** on a computer without Raspberry Pi GPIO, the motor step is skipped with a message, so the web part can be tested.
- **Private settings:** the UPI ID is read from an environment variable and is never stored in the code.
- **RFID terminal version:** the original program with RFID card login is kept in the `code/` folder.

## 🔧 Hardware Components
| Component | Quantity | Purpose |
|---|---|---|
| Raspberry Pi (with power supply and SD card) | 1 | Runs the web server, database and control logic |
| Dispensing motor (exact type not recorded) | 1 | Pushes the selected item out |
| Motor driver (exact type not recorded) | 1 | Supplies the motor current that a GPIO pin cannot give |
| External motor power supply | 1 | Powers the motor through the driver |
| RC522 RFID reader and RFID cards | 1 + cards | Used only in the original RFID terminal version |
| Smartphone with a UPI app | 1 | Used by the customer to pay |
| Jumper wires | As required | Electrical connections |

## 💻 Software Requirements
| Software / Library | Purpose |
|---|---|
| Python 3 | Programming language |
| Thonny (Python IDE) | Used to write and run the Python code during the project |
| Flask | Web server and pages |
| SQLite (built into Python) | Database for items, stock and sales |
| qrcode with Pillow | Creates the UPI QR code image |
| RPi.GPIO (Raspberry Pi only) | Controls the motor pin |
| pi-rc522 (Raspberry Pi only, RFID version) | Reads the RC522 RFID reader |
| pytest | Runs the automatic tests |
| Git | Version control |

Programming languages: Python 3, HTML and CSS.

## 📐 System Architecture
The user works in a web browser. The Flask application on the Raspberry Pi handles every request, reads and writes the SQLite database, creates the QR code and drives the motor through GPIO18 and a motor driver.

```mermaid
flowchart TB
    subgraph PRES["Presentation Layer"]
        U["User<br/>(Web browser)"]
        W["Web Pages (HTML)<br/>Items, Cart, QR, Done"]
        UPI["UPI App<br/>(PhonePe / GPay / Paytm)"]
    end
    subgraph APP["Application Layer (Raspberry Pi)"]
        F["Flask Web App<br/>(app.py)"]
        Q["QR Generator<br/>(qrcode library)"]
        H["Hardware Module<br/>(hardware.py)"]
    end
    subgraph DATA["Hardware and Data Layer"]
        DB[("SQLite Database<br/>items, transactions")]
        D["Motor Driver<br/>(type not recorded)"]
        M["Dispensing Motor"]
    end
    U <--> W
    W <-->|HTTP| F
    F --> Q
    F --> H
    F <-->|SQL| DB
    W -.->|scan QR| UPI
    H -->|GPIO18 PWM| D
    D --> M
```

### Main Modules
- **User Interface Module:** HTML pages for the items, cart, payment and result.
- **Application Module:** Flask routes in `app.py` that control the whole flow.
- **Data Module:** SQLite database handled by `database.py`.
- **Payment Module:** UPI link and QR code created in `app.py` with the `qrcode` library.
- **Hardware Module:** `hardware.py` runs the motor on the Raspberry Pi.

## 🔌 Circuit and Pin Configuration
The following pins are taken from the project code. The motor pin is set in `config.py`. The RC522 pins are the default pins of the `pi-rc522` library used by the RFID terminal version. Check them against your real wiring before use.

```mermaid
flowchart LR
    RC["RC522 RFID Reader<br/>(original RFID version)"]
    PI["Raspberry Pi<br/>(BCM numbering)"]
    DRV["Motor Driver<br/>(type not recorded)"]
    MOT["Dispensing Motor"]
    PS["External Power Supply"]
    RC ---|"SDA to GPIO8 (pin 24)"| PI
    RC ---|"SCK to GPIO11 (pin 23)"| PI
    RC ---|"MOSI to GPIO10 (pin 19)"| PI
    RC ---|"MISO to GPIO9 (pin 21)"| PI
    RC ---|"RST to GPIO25 (pin 22)"| PI
    RC ---|"3.3V to pin 1"| PI
    RC ---|"GND to pin 6"| PI
    PI -->|"GPIO18 (pin 12) PWM"| DRV
    DRV --> MOT
    PS -->|"motor power"| DRV
```

### Raspberry Pi Connections
| Component | Signal | Raspberry Pi GPIO | Board pin |
|---|---|---|---|
| Motor driver | Control (PWM) | GPIO 18 | 12 |
| RC522 | SDA | GPIO 8 | 24 |
| RC522 | SCK | GPIO 11 | 23 |
| RC522 | MOSI | GPIO 10 | 19 |
| RC522 | MISO | GPIO 9 | 21 |
| RC522 | RST | GPIO 25 | 22 |
| RC522 | 3.3V | 3.3V | 1 |
| RC522 | GND | GND | 6 |

### Motor Connection
The program sends a 50 Hz PWM signal on GPIO18, with a 60 percent duty cycle, for 1.5 seconds. *PWM (pulse width modulation) means the pin switches on and off quickly, and the duty cycle is the share of time it stays on.*

The signal goes to a motor driver, and the driver powers the motor from its own supply. The exact driver and motor models are not recorded in the project files, so choose a driver that suits your motor's voltage and current.

### Important Electrical Connections
- Connect the grounds of the Raspberry Pi, the motor driver and the motor supply together.
- Power the RC522 from **3.3V only**. 5V can damage it.
- Do not power a motor directly from a Raspberry Pi GPIO pin.
- Enable SPI on the Raspberry Pi before using the RC522 (`sudo raspi-config` → Interface Options → SPI).
- Check the pin numbering mode (BCM or BOARD) of each library on the real Raspberry Pi.

## 🧭 Working Principle
### 1. Initialization
When the program starts:
- The SQLite database and its two tables are created if they do not exist.
- Sample items are added if the items table is empty.
- The Flask server starts on port 5000 and waits for requests.

### 2. Item Selection and Cart
The home page shows each item with its price and stock. Each click on **Add** puts one unit in the cart, but only if the cart count is below the stock.

### 3. Billing and UPI QR Code
When the user presses **Proceed to Payment**, the program calculates the total and builds a UPI link:

```
upi://pay?pa=<UPI ID>&pn=<Name>&am=<Amount>&cu=INR
```

Here `pa` is the receiver's UPI ID, `pn` is the name, `am` is the amount and `cu` is the currency. The link is shown as a QR code.

### 4. Payment Confirmation
The user scans the QR code, pays with a UPI app and presses **I have paid**. This is a demonstration step and the bank is not checked.

### 5. Sale and Dispensing
The program checks the stock again, reduces it, saves the sale with the date and time, and runs the motor for 1.5 seconds. The cart is cleared and a thank-you page is shown.

### Payment Sequence
The diagram below shows who talks to whom, from adding items to the thank-you page.

```mermaid
sequenceDiagram
    actor User
    participant Web as Web Pages
    participant App as Flask App
    participant DB as SQLite
    participant Motor as Motor (GPIO18)
    User->>Web: Add items
    Web->>App: Add item to cart
    App-->>Web: Cart and total
    User->>Web: Proceed to Payment
    Web->>App: Request payment page and QR
    App-->>User: UPI QR code for the total
    User->>User: Pays with a UPI app (outside the program)
    User->>Web: I have paid (manual confirmation)
    Web->>App: POST /paid
    App->>DB: Check and reduce stock, save sale
    App->>Motor: Run for 1.5 seconds
    App-->>User: Thank-you page
```

## 🧠 Algorithm
```
START

Create database and sample items if needed
Start the web server

REPEAT (for each user):

    Show items with price and stock

    WHILE user is adding items:
        IF cart count of item < stock:
            Add one unit to the cart
        ELSE:
            Show "no more stock" message
        Update cart and total

    IF user presses Proceed to Payment:
        IF cart is empty:
            Show message and go back
        ELSE:
            Create UPI link for the total
            Show QR code

        WAIT for user to press "I have paid"

        IF stock is still enough for every item:
            Reduce stock
            Save sale with total and time
            Run motor for 1.5 seconds
            Clear cart and show thank-you page
        ELSE:
            Show message and go back to the home page

END REPEAT
```

## 🔄 Project Workflow
1. Start the Flask application on the Raspberry Pi.
2. The home page shows the items, price and stock.
3. The user adds items to the cart.
4. The cart shows the count, subtotals and total bill.
5. The user presses Proceed to Payment.
6. A UPI QR code is generated for the total.
7. The user pays with a UPI app and presses I have paid.
8. The stock is reduced and the sale is saved.
9. The motor runs to dispense the items.
10. The thank-you page is shown and the cycle repeats.

```mermaid
flowchart TD
    A([Start]) --> B["Web page shows items with price and stock"]
    B --> C["User adds an item to the cart"]
    C --> D{"Stock available?"}
    D -->|No| E["Show out of stock message"]
    E --> C
    D -->|Yes| F["Cart and total bill updated"]
    F --> G{"Proceed to payment?"}
    G -->|"No, add more items"| C
    G -->|Yes| H["UPI QR code generated for the total"]
    H --> I["User pays with a UPI app and presses I have paid<br/>(manual confirmation)"]
    I --> J["Stock reduced, sale saved, motor dispenses the item"]
    J --> K([End])
```

## 📥 Installation and Setup
### Step 1: Install Python 3
Download Python from https://www.python.org/downloads/. On Windows, tick **Add Python to PATH** during installation. Raspberry Pi OS already includes Python 3.

### Step 2: Download the Project
```bash
git clone https://github.com/sowmyasanikommu/smart_vending_machine_raspberrypi.git
cd smart_vending_machine_raspberrypi
```
You can also download the repository as a ZIP file from GitHub.

### Using Thonny (optional)
The project was written and run in the Thonny Python IDE. *An IDE is a program for writing and running code.* In Thonny, open `app.py` and press the green **Run** button (or `F5`). To install the libraries, use **Tools → Manage packages** and install `Flask` and `qrcode`, or run `pip install -r requirements.txt` in the Thonny shell.

### Step 3: Install the Requirements
```bash
pip install -r requirements.txt
```

### Step 4: Extra Setup on the Raspberry Pi Only
```bash
pip install RPi.GPIO
pip install pi-rc522      # only for the RFID terminal version
sudo raspi-config         # Interface Options -> SPI -> Enable (for the RC522)
```
Do not install `RPi.GPIO` on a normal laptop. The program skips the motor there.

## 🏃 How to Run
### On a Laptop (web part only)
1. Open a terminal in the project folder.
2. Optional: set your UPI ID. Without it, the QR code uses the placeholder ID `yourupi@bank`.

   Windows PowerShell:
   ```powershell
   $env:UPI_ID="yourname@bank"
   ```
   Linux / Raspberry Pi:
   ```bash
   export UPI_ID="yourname@bank"
   ```
3. Start the application:
   ```bash
   python app.py
   ```
4. Open `http://localhost:5000` in a browser.

### On the Raspberry Pi
Run the same steps. Then open `http://<raspberry-pi-ip>:5000` from any device on the same network. The motor runs after you press **I have paid**.

### Using the Machine
1. Click **Add** next to the items you want.
2. Check the cart and the total.
3. Click **Proceed to Payment** and scan the QR code.
4. Click **I have paid** to finish.

### Reset the Stock
Stop the program with `Ctrl + C`, delete the file `vending.db`, and run the program again.

### Run the Tests
```bash
pip install pytest
python -m pytest -q
```

### Run the RFID Terminal Version (Raspberry Pi only)
```bash
python code/machine_code.py
```
It needs the RC522 reader, the motor circuit and the Raspberry Pi libraries.

> Disconnect or safely isolate the motor supply during the first wiring checks. Test the motor with the machine secured.

## 🧩 Code Explanation
The main source file is `app.py`.

### Important Functions
| Function | File | Responsibility |
|---|---|---|
| `init_db()` | `database.py` | Creates the tables and adds sample items |
| `get_items()`, `get_item()` | `database.py` | Read items from the database |
| `complete_sale(cart)` | `database.py` | Checks stock, reduces it and saves the transaction |
| `index()` | `app.py` | Shows the items, cart and total |
| `add(item_id)` | `app.py` | Adds one unit to the cart if stock allows |
| `pay()` | `app.py` | Shows the payment page |
| `qr_png()` | `app.py` | Creates the UPI QR code image |
| `paid()` | `app.py` | Confirms the sale, runs the motor and clears the cart |
| `dispense()` | `hardware.py` | Runs the motor on GPIO18 for 1.5 seconds |

### Web Routes
| Route | Method | Action |
|---|---|---|
| `/` | GET | Items table, cart and total |
| `/add/<item_id>` | GET | Add one unit to the cart |
| `/clear` | GET | Empty the cart |
| `/pay` | GET | Scan and Pay page |
| `/qr.png` | GET | UPI QR code image |
| `/paid` | POST | Confirm the sale and dispense |

### Database Tables
| Table | Columns |
|---|---|
| `items` | `item_id`, `name`, `price`, `stock` |
| `transactions` | `tx_id`, `items`, `total`, `timestamp` |

### Important Configuration Values
| Parameter | Value | File |
|---|---|---|
| Database file | `vending.db` | `config.py` |
| UPI ID | Environment variable `UPI_ID` (default `yourupi@bank`) | `config.py` |
| Motor pin | GPIO 18 (BCM) | `config.py` |
| PWM frequency | 50 Hz | `hardware.py` |
| Motor duty cycle | 60 percent | `hardware.py` |
| Motor run time | 1.5 seconds | `hardware.py` |
| Web server port | 5000 | `app.py` |
| Sample items | Coke Rs. 1, Chips Rs. 20, Chocolate Rs. 25 (10 each) | `database.py` |

## 🧪 Testing and Results
The project includes automatic tests in `tests/test_app.py`. They check the web application logic. Run them with `python -m pytest -q`.

| Test Case | Expected Behaviour |
|---|---|
| Home page | Items, price and stock are shown |
| Cart total | Total matches the prices and counts |
| Payment confirmed | Stock falls by the bought count |
| Order cancelled before paying | Stock does not change |
| Add more than the stock | Cart stops at the available stock |
| Open payment page with empty cart | User returns with a message |
| QR image | A PNG image is returned (needs the `qrcode` library) |

The payment page was demonstrated with a small amount of Rs. 1, as shown in Fig 4.9 of the internship report.

The motor and RFID parts need a Raspberry Pi and have not been re-tested after the code was reorganised. No measured accuracy, response time or success rate is claimed in this repository.

## 📸 Screenshots
Pictures from the running application are kept in the `images/` folder.

| Home page | Cart |
|---|---|
| ![Home page](images/home.png) | ![Cart](images/cart.png) |

| Payment page | Thank-you page |
|---|---|
| ![Payment page](images/payment.png) | ![Thank-you page](images/dispensing.png) |

The QR code in the screenshots uses a placeholder UPI ID.

## 🚧 Safety and Implementation Notes
- **Keep your UPI ID private.** Set it with the `UPI_ID` environment variable. Never write it in the code or upload it to GitHub.
- **Payment is not verified.** Do not use this version to sell real products. Use a payment gateway with a webhook first.
- The Flask server in `app.py` is a development server. Do not open it to the internet.
- Change the `secret_key` in `app.py` before any real use.
- Do not power a motor directly from a Raspberry Pi GPIO pin. Use a motor driver and a separate supply.
- Power the RC522 from 3.3V only.
- Join the grounds of the Raspberry Pi, the driver and the motor supply.
- The RFID terminal version sets BCM pin numbering before it creates the RFID object, while the `pi-rc522` library has its own pin mode. Check this on the real Raspberry Pi.
- Check motor direction and dispensing with the machine secured before using it with real items.

## 🌍 Applications
- Cashless vending and snack machines.
- Campus, office and canteen counters.
- Self-service kiosks.
- Learning projects for embedded systems and web development.
- Prototypes for IoT payment systems.

## 📊 Advantages and Limitations
### Advantages
- Low-cost and easy to build with common parts.
- Combines hardware, web development and digital payment in one project.
- Works with any UPI app, and no card reader is needed.
- Stock changes only after payment, so cancelled orders do not lose stock.
- The web part can be tested on a laptop without a Raspberry Pi.

### Limitations
- Payment is confirmed by a button and is not checked with the bank.
- The motor runs for a fixed time, and no sensor checks that the item has dropped.
- There is no administrator page, so stock is refilled directly in the database.
- The cart is kept per browser session, with no user login in the web version.
- The exact motor, driver and power wiring are not recorded in the project files.
- The hardware parts have not been re-tested on a Raspberry Pi.

## 🚀 Future Enhancements
- **Automatic Payment Verification:** confirm payments with a payment gateway and a webhook (an automatic message sent when a payment succeeds).
- **Admin Page:** refill stock, change prices and view sales.
- **Item Drop Sensor:** check that the item has fallen before ending the sale.
- **LCD Display:** show the bill and status on the machine.
- **Multiple Motors:** one motor for each shelf.
- **RFID Login:** bring the RFID user identification into the web version.
- **Circuit Schematic:** prepare and verify a complete circuit diagram with all power connections.

## 📁 Repository Structure
```
smart_vending_machine_raspberrypi/
│
├── app.py
├── config.py
├── database.py
├── hardware.py
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── pay.html
│   └── done.html
│
├── static/
│   └── style.css
│
├── code/
│   └── machine_code.py        (original RFID terminal version)
│
├── tests/
│   ├── __init__.py
│   └── test_app.py
│
├── images/
│   ├── home.png
│   ├── cart.png
│   ├── payment.png
│   └── dispensing.png
│
├── report/
│   └── smart_vending_machine_report.pdf
│
├── .gitignore
├── LICENSE
└── README.md
```

## 🎓 Learning Outcomes
- Building a web application with Flask.
- Designing and using a SQLite database.
- Creating UPI payment links and QR codes.
- Controlling a motor with GPIO and PWM on a Raspberry Pi.
- Interfacing an RC522 RFID reader over SPI.
- Keeping secrets out of source code with environment variables.
- Writing automatic tests for a web application.
- Using Git and GitHub to document and share a project.

## 📚 References
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Python sqlite3 Documentation](https://docs.python.org/3/library/sqlite3.html)
- [python-qrcode Library](https://github.com/lincolnloop/python-qrcode)
- [Raspberry Pi Documentation](https://www.raspberrypi.com/documentation/)
- [pi-rc522 Library](https://github.com/ondryaso/pi-rc522)
- [NXP MFRC522 Datasheet](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)
- [NPCI (UPI)](https://www.npci.org.in/)
- [Thonny Python IDE](https://thonny.org/)

## 👤 Author
**Sowmya Sanikommu**

GitHub: [@sowmyasanikommu](https://github.com/sowmyasanikommu)

Project: Smart Vending Machine with UPI QR Payment Using Raspberry Pi

## 📜 License
This project is distributed under the MIT License. Refer to the `LICENSE` file for details.

⭐ If you find this project useful for learning embedded systems and web development, consider giving the repository a star.
