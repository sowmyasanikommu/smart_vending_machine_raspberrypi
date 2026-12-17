"""Run with:  python -m pytest -q   (from the project folder)"""
import os, sys, types, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
config.DB_FILE = os.path.join(tempfile.mkdtemp(), "test.db")   # use a throwaway database

import database, app as vending   # noqa: E402


def make_client():
    vending.app.config["TESTING"] = True
    return vending.app.test_client()


def test_home_page_lists_items():
    r = make_client().get("/")
    assert r.status_code == 200
    assert b"Coke" in r.data and b"Chips" in r.data and b"Chocolate" in r.data


def test_cart_total_and_payment_reduces_stock():
    c = make_client()
    c.get("/add/2"); c.get("/add/2"); c.get("/add/1")      # 2 Chips + 1 Coke
    page = c.get("/").data
    assert b"\xe2\x82\xb941" in page                        # total Rs.41
    before = database.get_item(2)["stock"]
    r = c.post("/paid")
    assert r.status_code == 200 and b"Thank you" in r.data
    assert database.get_item(2)["stock"] == before - 2


def test_stock_not_reduced_without_payment():
    c = make_client()
    before = database.get_item(3)["stock"]
    c.get("/add/3")
    c.get("/clear")                                         # user cancels
    assert database.get_item(3)["stock"] == before


def test_cannot_add_more_than_stock():
    c = make_client()
    stock = database.get_item(3)["stock"]
    for _ in range(stock + 3):
        c.get("/add/3")
    with c.session_transaction() as s:
        assert s["cart"]["3"] == stock


def test_empty_cart_cannot_pay():
    r = make_client().get("/pay", follow_redirects=True)
    assert b"cart is empty" in r.data.lower()


def test_qr_route_makes_png_when_library_present():
    try:
        import qrcode  # noqa: F401
    except ImportError:
        import pytest; pytest.skip("qrcode not installed")
    c = make_client()
    c.get("/add/1")
    r = c.get("/qr.png")
    assert r.status_code == 200 and r.mimetype == "image/png"
