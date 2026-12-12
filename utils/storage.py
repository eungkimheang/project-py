import json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MENU_FILE = DATA / "menu.json"
TABLES_FILE = DATA / "tables.json"
ORDERS_FILE = DATA / "orders.json"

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

def save_json(path, data):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    temp.replace(path)

def load_json(path, default):
    DATA.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        save_json(path, default)
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default.copy()

def load_menu():
    return load_json(MENU_FILE, DEFAULT_MENU)

def save_menu(data):
    save_json(MENU_FILE, data)

def load_tables():
    return load_json(TABLES_FILE, DEFAULT_TABLES)

def save_tables(data):
    save_json(TABLES_FILE, data)

def load_orders():
    return load_json(ORDERS_FILE, [])

def save_orders(data):
    save_json(ORDERS_FILE, data)

def make_id(prefix):
    return prefix + datetime.now().strftime("%Y%m%d%H%M%S%f")
