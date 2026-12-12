
from pathlib import Path
from datetime import datetime
import tempfile
import ast

# Use writable temporary directory on Vercel
DATA = Path(tempfile.gettempdir()) / "restaurant_data"

MENU_FILE = DATA / "menu.txt"
TABLES_FILE = DATA / "tables.txt"
ORDERS_FILE = DATA / "orders.txt"

DEFAULT_MENU = [
    {"id": "M001", "name": "Fried Rice", "category": "Main Course", "price": 12000, "available": True},
    {"id": "M002", "name": "Chicken Soup", "category": "Soup", "price": 10000, "available": True},
    {"id": "M003", "name": "Iced Coffee", "category": "Drink", "price": 7000, "available": True},
    {"id": "M004", "name": "French Fries", "category": "Snack", "price": 8000, "available": True}
]

DEFAULT_TABLES = [
    {"id": "T001", "number": 1, "capacity": 2, "status": "Available"},
    {"id": "T002", "number": 2, "capacity": 4, "status": "Available"},
    {"id": "T003", "number": 3, "capacity": 4, "status": "Available"},
    {"id": "T004", "number": 4, "capacity": 6, "status": "Available"}
]


def save_txt(path, data):
    DATA.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        file.write(repr(data))


def load_txt(path, default):
    DATA.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        save_txt(path, default)

    try:
        with path.open("r", encoding="utf-8") as file:
            return ast.literal_eval(file.read())

    except (ValueError, SyntaxError, OSError):
        return default.copy()


def load_menu():
    return load_txt(MENU_FILE, DEFAULT_MENU)


def save_menu(data):
    save_txt(MENU_FILE, data)


def load_tables():
    return load_txt(TABLES_FILE, DEFAULT_TABLES)


def save_tables(data):
    save_txt(TABLES_FILE, data)


def load_orders():
    return load_txt(ORDERS_FILE, [])


def save_orders(data):
    save_txt(ORDERS_FILE, data)


def make_id(prefix):
    return prefix + datetime.now().strftime("%Y%m%d%H%M%S%f")
