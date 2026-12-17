"""Smart Vending Machine: Flask web app.
Flow: pick items -> cart -> Proceed to Payment -> UPI QR -> "I have paid" -> dispense."""
import io
from urllib.parse import quote

from flask import Flask, render_template, redirect, url_for, session, send_file, flash

import database
import hardware
from config import UPI_ID, PAYEE_NAME

app = Flask(__name__)
app.secret_key = "change-this-in-real-use"   # needed for the session cart
database.init_db()


def get_cart():
    return {int(k): v for k, v in session.get("cart", {}).items()}


def cart_lines(cart):
    lines, total = [], 0
    for item_id, count in cart.items():
        item = database.get_item(item_id)
        if item:
            subtotal = item["price"] * count
            total += subtotal
            lines.append({"name": item["name"], "count": count, "subtotal": subtotal})
    return lines, total


@app.route("/")
def index():
    cart = get_cart()
    lines, total = cart_lines(cart)
    return render_template("index.html", items=database.get_items(), lines=lines, total=total)


@app.route("/add/<int:item_id>")
def add(item_id):
    item = database.get_item(item_id)
    cart = get_cart()
    if item is None:
        flash("Invalid item.")
    elif cart.get(item_id, 0) >= item["stock"]:
        flash(f'Sorry, no more {item["name"]} in stock.')
    else:
        cart[item_id] = cart.get(item_id, 0) + 1
        session["cart"] = cart
    return redirect(url_for("index"))


@app.route("/clear")
def clear():
    session.pop("cart", None)
    return redirect(url_for("index"))


@app.route("/pay")
def pay():
    lines, total = cart_lines(get_cart())
    if total == 0:
        flash("Your cart is empty.")
        return redirect(url_for("index"))
    return render_template("pay.html", total=total)


@app.route("/qr.png")
def qr_png():
    import qrcode   # pip install qrcode[pil]
    _, total = cart_lines(get_cart())
    upi_url = f"upi://pay?pa={UPI_ID}&pn={quote(PAYEE_NAME)}&am={total:g}&cu=INR"
    img = qrcode.make(upi_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


@app.route("/paid", methods=["POST"])
def paid():
    """Demo step: the user confirms payment by pressing 'I have paid'.
    This does NOT check the bank. See README for gateway/webhook idea."""
    cart = get_cart()
    total = database.complete_sale(cart)
    if total is None:
        flash("Stock changed. Please try again.")
        return redirect(url_for("index"))
    hardware.dispense()
    session.pop("cart", None)
    return render_template("done.html", total=total)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
