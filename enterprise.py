"""Reproducible, decision-time synthetic data and procurement calculations."""
import random
import sqlite3

from inventory_tools import assess_delay_impact, simulate_inventory
from mitigation_tools import score_option

DDL = """
CREATE TABLE IF NOT EXISTS purchase_orders (
    order_id TEXT PRIMARY KEY, supplier_id TEXT NOT NULL, product_id TEXT NOT NULL,
    ordered_qty INTEGER NOT NULL CHECK(ordered_qty > 0), status TEXT NOT NULL,
    original_day INTEGER NOT NULL, revised_day INTEGER, expedite_day INTEGER,
    expedite_fee INTEGER CHECK(expedite_fee >= 0));
CREATE TABLE IF NOT EXISTS inventory (
    product_id TEXT PRIMARY KEY, opening_stock INTEGER NOT NULL, safety_stock INTEGER NOT NULL,
    daily_demand INTEGER NOT NULL, loss_per_unit INTEGER NOT NULL, horizon INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS offers (
    product_id TEXT NOT NULL, supplier_id TEXT NOT NULL, qualified INTEGER NOT NULL,
    arrival_day INTEGER NOT NULL, min_lot INTEGER NOT NULL, capacity INTEGER NOT NULL,
    unit_price INTEGER NOT NULL, freight INTEGER NOT NULL, PRIMARY KEY(product_id,supplier_id));
CREATE TABLE IF NOT EXISTS simulations (
    run_id TEXT PRIMARY KEY, option_id TEXT NOT NULL);
"""


def seed(db: sqlite3.Connection, seed_value: int = 42) -> None:
    """Install the fixtures once. Existing decisions and business rows are preserved."""
    db.executescript(DDL)
    inventory = [
        ("BEARING", 1200, 300, 150, 500, 15),
        ("SEAL", 90, 15, 10, 80, 10),
        ("VALVE", 20, 5, 10, 100, 10),
        ("GEAR", 10, 5, 10, 100, 10),
    ]
    orders = [
        ("PO-101","S004","BEARING",2000,"open",5,12,8,45000),
        ("PO-102","S004","BEARING",500,"open",20,25,None,None),
        ("PO-201","S007","SEAL",100,"open",3,8,4,350),
        ("PO-301","S008","VALVE",100,"open",2,6,3,8000),
        ("PO-401","S009","GEAR",100,"open",2,None,None,None),
    ]
    # Reproducible distractor rows; closed orders cannot replenish open cases.
    rng = random.Random(seed_value)
    for index in range(12):
        base = rng.choice(orders[:4])
        orders.append((f"C-{index:02}", base[1], base[2], rng.choice([100,500,2000]),
                       "closed", 1, 1, None, None))
    offers = [
        ("BEARING","ALT-A",1,8,100,500,65,2000),
        ("BEARING","ALT-B",0,6,50,800,30,1000),
        ("SEAL","ALT-C",1,4,10,30,12,150),
        ("VALVE","ALT-D",0,3,10,60,5,50),
    ]
    with db:
        db.executemany("INSERT OR IGNORE INTO inventory VALUES (?,?,?,?,?,?)", inventory)
        db.executemany("INSERT OR IGNORE INTO purchase_orders VALUES (?,?,?,?,?,?,?,?,?)", orders)
        db.executemany("INSERT OR IGNORE INTO offers VALUES (?,?,?,?,?,?,?,?)", offers)


def facts(db, order_id):
    cursor = db.execute("""SELECT p.*, i.opening_stock, i.safety_stock, i.daily_demand,
        i.loss_per_unit, i.horizon FROM purchase_orders p JOIN inventory i USING(product_id)
        WHERE order_id=? AND status='open'""", (order_id,))
    row = cursor.fetchone()
    if row is None:
        raise ValueError("Open order or inventory snapshot unavailable")
    record = dict(zip((column[0] for column in cursor.description), row))
    receipts = db.execute("""SELECT revised_day, SUM(ordered_qty) FROM purchase_orders
        WHERE status='open' AND product_id=? AND order_id<>? AND revised_day BETWEEN 1 AND ?
        GROUP BY revised_day""", (record["product_id"],order_id,record["horizon"]))
    record["other_confirmed_arrivals"] = dict(receipts)
    return record


def impact(record):
    demand = [record["daily_demand"]] * record["horizon"]
    args = (record["opening_stock"], demand, record["ordered_qty"],
            record["original_day"], record["revised_day"], record["loss_per_unit"])
    other = record["other_confirmed_arrivals"]
    result = assess_delay_impact(*args, other_arrivals=other)
    arrivals = dict(other)
    arrivals[record["revised_day"]] = arrivals.get(record["revised_day"],0) + args[2]
    daily = simulate_inventory(args[0], demand, arrivals)
    result.update(
        coverage_days=(args[0] / record["daily_demand"] if record["daily_demand"] else None),
        first_safety_breach=next((r["day"] for r in daily if r["closing_stock"] < record["safety_stock"]), None),
        stockout_days=sum(r["unmet"] > 0 for r in daily),
        daily=daily,
    )
    return result


def alternatives(db, record):
    """Enumerate wait, expedite, and feasible lots from one alternate at a time."""
    options = []
    def add(key, arrivals, cost):
        schedule = dict(record["other_confirmed_arrivals"])
        for day, quantity in arrivals.items():
            schedule[day] = schedule.get(day,0) + quantity
        scores = score_option(record["opening_stock"], [record["daily_demand"]]*record["horizon"],
                              schedule, cost, record["loss_per_unit"])
        options.append({"option_id": key, "arrivals": schedule, **scores})

    day, qty = record["revised_day"], record["ordered_qty"]
    add("wait", {day: qty}, 0)
    if record["expedite_day"] is not None and record["expedite_day"] < day:
        add("expedite", {record["expedite_day"]: qty}, record["expedite_fee"])
    offers = db.execute("""SELECT supplier_id,arrival_day,min_lot,capacity,unit_price,freight
        FROM offers WHERE product_id=? AND qualified=1 ORDER BY supplier_id""", (record["product_id"],))
    for supplier, arrival, lot, capacity, price, freight in offers:
        for units in range(lot, capacity+1, lot):
            schedule = {day: qty}
            schedule[arrival] = schedule.get(arrival, 0) + units
            add(f"buy-{supplier}-{units}", schedule, units * price + freight)
    for option in options:
        option["net_benefit_inr"] = options[0]["total_cost_inr"] - option["total_cost_inr"]
    return sorted(options, key=lambda x: (x["total_cost_inr"], x["incremental_cost_inr"], x["option_id"]))
