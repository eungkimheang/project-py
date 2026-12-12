from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from utils.storage import (
    load_menu, save_menu, load_tables, save_tables,
    load_orders, save_orders, make_id
)

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"


def find_menu_item(item_id):
    return next((item for item in load_menu() if item["id"] == item_id), None)


def find_order(order_id):
    return next((order for order in load_orders() if order["id"] == order_id), None)


@app.route("/")
def dashboard():
    menu = load_menu()
    tables = load_tables()
    orders = load_orders()
    today = datetime.now().strftime("%Y-%m-%d")
    today_orders = [o for o in orders if o.get("date", "").startswith(today)]
    revenue = sum(int(o.get("total", 0)) for o in today_orders if o.get("status") == "Paid")
    pending = sum(1 for o in orders if o.get("status") == "Pending")
    return render_template(
        "dashboard.html",
        menu_count=len(menu),
        table_count=len(tables),
        available_tables=sum(1 for t in tables if t["status"] == "Available"),
        today_orders=len(today_orders),
        today_revenue=revenue,
        pending_orders=pending,
        recent_orders=sorted(orders, key=lambda o: o.get("date", ""), reverse=True)[:6]
    )


@app.route("/menu")
def menu_page():
    query = request.args.get("q", "").strip().lower()
    items = load_menu()
    if query:
        items = [i for i in items if query in i["name"].lower() or query in i["category"].lower()]
    return render_template("menu.html", items=items, query=query)


@app.route("/menu/add", methods=["GET", "POST"])
def menu_add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        try:
            price = int(request.form.get("price", ""))
        except ValueError:
            price = -1
        if not name or not category or price < 0:
            flash("សូមបញ្ចូលឈ្មោះ ប្រភេទ និងតម្លៃត្រឹមត្រូវ។", "danger")
            return render_template("menu_form.html", item=None)
        items = load_menu()
        items.append({
            "id": make_id("M"),
            "name": name,
            "category": category,
            "price": price,
            "available": request.form.get("available") == "on"
        })
        save_menu(items)
        flash("បានបន្ថែមមុខម្ហូបដោយជោគជ័យ។", "success")
        return redirect(url_for("menu_page"))
    return render_template("menu_form.html", item=None)


@app.route("/menu/edit/<item_id>", methods=["GET", "POST"])
def menu_edit(item_id):
    items = load_menu()
    item = next((i for i in items if i["id"] == item_id), None)
    if item is None:
        abort(404)
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        try:
            price = int(request.form.get("price", ""))
        except ValueError:
            price = -1
        if not name or not category or price < 0:
            flash("សូមបញ្ចូលព័ត៌មានឱ្យបានត្រឹមត្រូវ។", "danger")
            return render_template("menu_form.html", item=item)
        item.update({
            "name": name,
            "category": category,
            "price": price,
            "available": request.form.get("available") == "on"
        })
        save_menu(items)
        flash("បានកែប្រែមុខម្ហូបដោយជោគជ័យ។", "success")
        return redirect(url_for("menu_page"))
    return render_template("menu_form.html", item=item)


@app.route("/menu/delete/<item_id>", methods=["POST"])
def menu_delete(item_id):
    items = load_menu()
    updated = [i for i in items if i["id"] != item_id]
    if len(updated) == len(items):
        abort(404)
    save_menu(updated)
    flash("បានលុបមុខម្ហូប។", "success")
    return redirect(url_for("menu_page"))


@app.route("/tables", methods=["GET", "POST"])
def tables_page():
    tables = load_tables()
    if request.method == "POST":
        try:
            number = int(request.form.get("number", ""))
            capacity = int(request.form.get("capacity", ""))
        except ValueError:
            number, capacity = 0, 0
        if number <= 0 or capacity <= 0:
            flash("លេខតុ និងចំនួនកៅអីត្រូវតែជាលេខវិជ្ជមាន។", "danger")
        elif any(t["number"] == number for t in tables):
            flash("លេខតុនេះមានរួចហើយ។", "danger")
        else:
            tables.append({"id": make_id("T"), "number": number, "capacity": capacity, "status": "Available"})
            save_tables(tables)
            flash("បានបន្ថែមតុថ្មី។", "success")
        return redirect(url_for("tables_page"))
    return render_template("tables.html", tables=sorted(tables, key=lambda t: t["number"]))


@app.route("/tables/status/<table_id>", methods=["POST"])
def table_status(table_id):
    tables = load_tables()
    table = next((t for t in tables if t["id"] == table_id), None)
    if table is None:
        abort(404)
    new_status = request.form.get("status")
    if new_status not in ("Available", "Occupied", "Reserved"):
        abort(400)
    table["status"] = new_status
    save_tables(tables)
    flash("បានកែប្រែស្ថានភាពតុ។", "success")
    return redirect(url_for("tables_page"))


@app.route("/orders")
def orders_page():
    orders = sorted(load_orders(), key=lambda o: o.get("date", ""), reverse=True)
    return render_template("orders.html", orders=orders)


@app.route("/orders/new", methods=["GET", "POST"])
def order_new():
    menu = [m for m in load_menu() if m.get("available", True)]
    tables = load_tables()
    if request.method == "POST":
        customer = request.form.get("customer", "").strip() or "Walk-in"
        table_id = request.form.get("table_id", "")
        table = next((t for t in tables if t["id"] == table_id), None) if table_id else None
        if table_id and (table is None or table["status"] != "Available"):
            flash("តុនេះមិនទំនេរទេ។ សូមជ្រើសតុផ្សេង។", "danger")
            return render_template("order_new.html", menu=menu, tables=tables)

        items = []
        total = 0
        for menu_item in menu:
            raw_qty = request.form.get(f'qty_{menu_item["id"]}', "0")
            try:
                qty = int(raw_qty)
            except ValueError:
                qty = 0
            if qty < 0:
                qty = 0
            if qty:
                subtotal = int(menu_item["price"]) * qty
                total += subtotal
                items.append({
                    "menu_id": menu_item["id"], "name": menu_item["name"],
                    "price": int(menu_item["price"]), "quantity": qty, "subtotal": subtotal
                })
        if not items:
            flash("សូមជ្រើសរើសមុខម្ហូបយ៉ាងហោចណាស់មួយ។", "danger")
            return render_template("order_new.html", menu=menu, tables=tables)

        order = {
            "id": make_id("O"),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "customer": customer,
            "table_id": table_id,
            "table_number": table["number"] if table else "Takeaway",
            "items": items,
            "total": total,
            "payment": 0,
            "change": 0,
            "status": "Pending"
        }
        orders = load_orders()
        orders.append(order)
        save_orders(orders)
        if table:
            table["status"] = "Occupied"
            save_tables(tables)
        flash("បានបង្កើតការកម្ម៉ង់ថ្មី។", "success")
        return redirect(url_for("order_detail", order_id=order["id"]))
    return render_template("order_new.html", menu=menu, tables=tables)


@app.route("/orders/<order_id>")
def order_detail(order_id):
    order = find_order(order_id)
    if order is None:
        abort(404)
    return render_template("order_detail.html", order=order)


@app.route("/orders/<order_id>/pay", methods=["POST"])
def order_pay(order_id):
    orders = load_orders()
    order = next((o for o in orders if o["id"] == order_id), None)
    if order is None:
        abort(404)
    if order["status"] == "Paid":
        flash("ការកម្ម៉ង់នេះបានបង់ប្រាក់រួចហើយ។", "info")
        return redirect(url_for("order_detail", order_id=order_id))
    try:
        payment = int(request.form.get("payment", ""))
    except ValueError:
        payment = -1
    if payment < int(order["total"]):
        flash("ប្រាក់ដែលទទួលបានមិនគ្រប់ចំនួនទេ។", "danger")
        return redirect(url_for("order_detail", order_id=order_id))
    order["payment"] = payment
    order["change"] = payment - int(order["total"])
    order["status"] = "Paid"
    save_orders(orders)

    tables = load_tables()
    if order.get("table_id"):
        for table in tables:
            if table["id"] == order["table_id"]:
                table["status"] = "Available"
        save_tables(tables)
    flash("ការទូទាត់បានជោគជ័យ។", "success")
    return redirect(url_for("order_detail", order_id=order_id))


@app.route("/orders/<order_id>/cancel", methods=["POST"])
def order_cancel(order_id):
    orders = load_orders()
    order = next((o for o in orders if o["id"] == order_id), None)
    if order is None:
        abort(404)
    if order["status"] == "Paid":
        flash("មិនអាចលុបការកម្ម៉ង់ដែលបានបង់ប្រាក់រួចទេ។", "warning")
        return redirect(url_for("order_detail", order_id=order_id))
    order["status"] = "Cancelled"
    save_orders(orders)
    tables = load_tables()
    if order.get("table_id"):
        for table in tables:
            if table["id"] == order["table_id"]:
                table["status"] = "Available"
        save_tables(tables)
    flash("បានបោះបង់ការកម្ម៉ង់។", "info")
    return redirect(url_for("orders_page"))


if __name__ == "__main__":
    app.run(debug=True)
