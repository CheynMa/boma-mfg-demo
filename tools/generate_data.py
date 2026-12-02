import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 42
FIRST_MONDAY = date(2026, 4, 6)
WEEKS = 8
ORDERS_PER_WEEK = 24
REWORKS_PER_WEEK = 2
FORMAT_SWITCH = datetime(2026, 5, 4)
UNKNOWN_PRODUCT_ORDERS = {2 * 24 + 5, 3 * 24 + 11, 6 * 24 + 3}

PRODUCTS = [
    ("P001", "BW-250", "Boterhamworst 250 g", "boterhamworst"),
    ("P002", "BW-500", "Boterhamworst 500 g", "boterhamworst"),
    ("P003", "HE-200", "Hesp 200 g", "hesp"),
    ("P004", "HE-400", "Hesp 400 g", "hesp"),
    ("P005", "PA-150", "Paté 150 g", "pate"),
    ("P006", "PA-300", "Paté 300 g", "pate"),
    ("P007", "SA-100", "Salami 100 g", "salami"),
    ("P008", "SA-250", "Salami 250 g", "salami"),
]
WORK_CENTERS = [("WC-COOK", "Koken"), ("WC-SLICE", "Snijden"), ("WC-PACK", "Verpakken")]
MACHINES = [
    ("M-01", "WC-COOK", "Kookketel 1"),
    ("M-02", "WC-COOK", "Kookketel 2"),
    ("M-03", "WC-SLICE", "Snijmachine 1"),
    ("M-04", "WC-SLICE", "Snijmachine 2"),
    ("M-05", "WC-PACK", "Verpakkingslijn 1"),
    ("M-06", "WC-PACK", "Verpakkingslijn 2"),
]
OPERATORS = ["Jan Peeters", "Els Claes", "Tom Maes", "Sara Willems", "Koen Jacobs", "Lies Mertens"]
DOWNTIME_REASONS = ["onderhoud", "storing", "omstellen", "grondstoftekort"]
INVALID_DOWNTIME = {
    "machine_id": "M-03",
    "start_ts": "2026-05-20T14:30:00",
    "end_ts": "2026-05-20T13:50:00",
    "reason": "storing",
}


def order_numbers(rng):
    total = WEEKS * ORDERS_PER_WEEK
    bases = [600 + (i * 7) % 800 for i in range(total)]
    return bases


def mes_number(base, suffix, ts):
    width = 8 if ts >= FORMAT_SWITCH else 4
    return f"{base:0{width}d}{suffix}"


def build():
    rng = random.Random(SEED)
    bases = order_numbers(rng)
    erp_orders, aps_rows, mes_events, downtime = [], [], [], []
    event_seq = 0

    def add_events(base, suffix, planned_start, planned_qty, machine_ids):
        nonlocal event_seq
        count = rng.choice([2, 3])
        total_good = round(planned_qty * rng.uniform(0.95, 0.99))
        shares = [rng.random() + 0.5 for _ in range(count)]
        scale = sum(shares)
        for k in range(count):
            good = round(total_good * shares[k] / scale)
            scrap = rng.randint(0, max(1, good // 40))
            ts = planned_start + timedelta(minutes=30 + k * 100 + rng.randint(0, 40))
            event_seq += 1
            mes_events.append(
                {
                    "event_id": f"E{event_seq:06d}",
                    "order_number": mes_number(base, suffix, ts),
                    "machine_id": rng.choice(machine_ids),
                    "event_ts": ts.strftime("%Y-%m-%dT%H:%M:%S"),
                    "qty_good": good,
                    "qty_scrap": scrap,
                    "operator": rng.choice(OPERATORS),
                }
            )

    pack_machines = ["M-05", "M-06"]
    for w in range(WEEKS):
        monday = FIRST_MONDAY + timedelta(days=7 * w)
        week_indexes = list(range(w * ORDERS_PER_WEEK, (w + 1) * ORDERS_PER_WEEK))
        rework_picks = set(rng.sample(week_indexes, REWORKS_PER_WEEK))
        for i in week_indexes:
            base = bases[i]
            product = rng.choice(PRODUCTS)
            day = rng.randint(0, 4)
            start = datetime.combine(monday + timedelta(days=day), datetime.min.time()) + timedelta(
                hours=rng.choice([6, 10, 14])
            )
            end = start + timedelta(hours=4)
            qty = rng.randint(400, 650)
            erp_orders.append(
                {
                    "order_number": f"PO-{base:04d}",
                    "product_code": product[1],
                    "planned_qty": qty,
                    "planned_start": start.strftime("%Y-%m-%dT%H:%M:%S"),
                    "planned_end": end.strftime("%Y-%m-%dT%H:%M:%S"),
                    "status": "closed",
                }
            )
            code = product[1].lower() + (" " if i in UNKNOWN_PRODUCT_ORDERS else "")
            run1 = (start - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
            run2 = (start - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S")
            aps_rows.append(
                {
                    "plan_run_ts": run1,
                    "order_number": f"PO-{base:04d}",
                    "product_code": code,
                    "planned_qty": round(qty * rng.uniform(0.9, 1.1)),
                    "planned_start": start.strftime("%Y-%m-%dT%H:%M:%S"),
                }
            )
            aps_rows.append(
                {
                    "plan_run_ts": run2,
                    "order_number": f"PO-{base:04d}",
                    "product_code": code,
                    "planned_qty": qty,
                    "planned_start": start.strftime("%Y-%m-%dT%H:%M:%S"),
                }
            )
            add_events(base, "", start, qty, pack_machines)
            if i in rework_picks:
                rework_qty = rng.randint(100, 200)
                rework_start = start + timedelta(days=1)
                erp_orders.append(
                    {
                        "order_number": f"PO-{base:04d}-R1",
                        "product_code": product[1],
                        "planned_qty": rework_qty,
                        "planned_start": rework_start.strftime("%Y-%m-%dT%H:%M:%S"),
                        "planned_end": (rework_start + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S"),
                        "status": "closed",
                    }
                )
                add_events(base, "-R1", rework_start, rework_qty, pack_machines)
        for _ in range(3):
            machine = rng.choice(MACHINES)[0]
            start = datetime.combine(monday + timedelta(days=rng.randint(0, 4)), datetime.min.time()) + timedelta(
                hours=rng.randint(6, 16)
            )
            downtime.append(
                {
                    "downtime_id": f"D{len(downtime) + 1:05d}",
                    "machine_id": machine,
                    "start_ts": start.strftime("%Y-%m-%dT%H:%M:%S"),
                    "end_ts": (start + timedelta(minutes=rng.randint(15, 120))).strftime("%Y-%m-%dT%H:%M:%S"),
                    "reason": rng.choice(DOWNTIME_REASONS),
                }
            )

    duplicates = rng.sample(mes_events, max(1, len(mes_events) // 100))
    mes_events.extend(dict(e) for e in duplicates)
    mes_events.sort(key=lambda e: (e["event_ts"], e["event_id"]))
    downtime.append({"downtime_id": f"D{len(downtime) + 1:05d}", **INVALID_DOWNTIME})
    return erp_orders, aps_rows, mes_events, downtime


MOVEMENT_TYPES = ["receipt", "issue", "issue", "adjustment"]
UNKNOWN_MOVEMENT_PRODUCT = "XX-999"


def build_inventory_movements():
    rng = random.Random(SEED + 1)
    rows = []
    for w in range(WEEKS):
        monday = FIRST_MONDAY + timedelta(days=7 * w)
        for _ in range(10):
            product = rng.choice(PRODUCTS)[1]
            kind = rng.choice(MOVEMENT_TYPES)
            qty = rng.randint(50, 400) if kind != "adjustment" else rng.randint(1, 20)
            ts = datetime.combine(monday + timedelta(days=rng.randint(0, 4)), datetime.min.time()) + timedelta(
                hours=rng.randint(6, 18), minutes=rng.randint(0, 59)
            )
            rows.append([f"IM{len(rows) + 1:05d}", product, kind, qty, ts.strftime("%Y-%m-%dT%H:%M:%S")])
    for i in rng.sample(range(len(rows)), 6):
        rows[i][1] = rows[i][1].lower()
    rows[rng.randrange(len(rows))][1] = UNKNOWN_MOVEMENT_PRODUCT
    return rows


def write_csv(path, header, rows):
    lines = [",".join(header)] + [",".join(str(v) for v in row) for row in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def main(target="data/seed"):
    out = Path(target)
    out.mkdir(parents=True, exist_ok=True)
    erp_orders, aps_rows, mes_events, downtime = build()
    write_csv(out / "erp_product.csv", ["product_id", "product_code", "product_name", "family"], PRODUCTS)
    write_csv(out / "erp_work_center.csv", ["work_center_id", "work_center_name"], WORK_CENTERS)
    write_csv(out / "erp_machine.csv", ["machine_id", "work_center_id", "machine_name"], MACHINES)
    header = ["order_number", "product_code", "planned_qty", "planned_start", "planned_end", "status"]
    write_csv(out / "erp_production_order.csv", header, [[o[h] for h in header] for o in erp_orders])
    write_jsonl(out / "aps_planned_order.jsonl", aps_rows)
    write_jsonl(out / "mes_production_event.jsonl", mes_events)
    write_jsonl(out / "mes_downtime_event.jsonl", downtime)
    write_csv(
        out / "erp_inventory_movement.csv",
        ["movement_id", "product_code", "movement_type", "qty", "movement_ts"],
        build_inventory_movements(),
    )
    return {"erp_orders": len(erp_orders), "aps_rows": len(aps_rows), "mes_events": len(mes_events)}


if __name__ == "__main__":
    print(main(*sys.argv[1:]))
