import sqlite3
import os

DB_PATH = os.getenv("DEMO_DB_PATH", "erp_demo.db")


def seed():
    if os.path.exists(DB_PATH):
        print(f"[SEED] {DB_PATH} ya existe. No se sobreescribe.")
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS maintenance_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_code TEXT NOT NULL,
            asset_name TEXT NOT NULL,
            maint_type TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL UNIQUE,
            item_name TEXT NOT NULL,
            warehouse TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            reorder_level INTEGER NOT NULL DEFAULT 10
        )
    """)

    maintenance = [
        ("PUMP-001", "Centrifugal Pump A", "Preventive", "2026-12-15", "pending"),
        ("PUMP-002", "Centrifugal Pump B", "Corrective", "2026-11-20", "overdue"),
        ("VALVE-01", "Ball Valve 4in", "Preventive", "2027-01-10", "pending"),
        ("MOTOR-05", "Motor 5HP", "Corrective", "2026-12-01", "pending"),
        ("FILTER-12", "Oil Filter", "Preventive", "2026-12-20", "pending"),
        ("TANK-03", "Storage Tank", "Inspection", "2026-10-05", "overdue"),
        ("PIPE-08", "Pipeline Segment", "Corrective", "2027-02-14", "pending"),
        ("COMP-04", "Compressor", "Preventive", "2026-12-30", "pending"),
        ("SEAL-07", "Mechanical Seal", "Corrective", "2026-11-30", "overdue"),
        ("BEAR-11", "Bearing Set", "Preventive", "2027-03-01", "pending"),
    ]

    inventory = [
        ("SKU-1001", "Gasket 2in", "Warehouse A", 2, 10),
        ("SKU-1002", "O-Ring Kit", "Warehouse B", 0, 5),
        ("SKU-1003", "Bearing 6204", "Warehouse A", 8, 10),
        ("SKU-1004", "Seal Kit", "Warehouse C", 15, 20),
        ("SKU-1005", "Filter Element", "Warehouse A", 1, 10),
        ("SKU-1006", "Valve Seat", "Warehouse B", 20, 15),
        ("SKU-1007", "Pump Impeller", "Warehouse C", 3, 5),
        ("SKU-1008", "Motor Coupling", "Warehouse A", 0, 3),
        ("SKU-1009", "Pressure Gauge", "Warehouse B", 12, 10),
        ("SKU-1010", "Flange Set", "Warehouse C", 7, 10),
    ]

    cur.executemany(
        "INSERT INTO maintenance_orders (asset_code, asset_name, maint_type, due_date, status) VALUES (?, ?, ?, ?, ?)",
        maintenance,
    )
    cur.executemany(
        "INSERT INTO inventory (sku, item_name, warehouse, quantity, reorder_level) VALUES (?, ?, ?, ?, ?)",
        inventory,
    )

    conn.commit()
    conn.close()
    print(f"[SEED] Base de datos creada: {DB_PATH}")
    print(f"[SEED] {len(maintenance)} órdenes de mantenimiento insertadas.")
    print(f"[SEED] {len(inventory)} ítems de inventario insertados.")


if __name__ == "__main__":
    seed()