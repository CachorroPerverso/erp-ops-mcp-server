import os
import re
import sqlite3
import logging
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s [AUDIT] %(message)s")
logger = logging.getLogger("erp-ops-readonly")

mcp = FastMCP("erp-ops-readonly")

DB_PATH = os.getenv("DEMO_DB_PATH", "erp_demo.db")

# Bloquea sentencias de escritura y comandos peligrosos de SQL
FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|ATTACH|PRAGMA|EXEC|EXECUTE|MERGE)\b",
    re.IGNORECASE,
)

# Bloquea comentarios de línea (--) y de bloque (/* */) para prevenir ofuscación de inyección
FORBIDDEN_COMMENTS = re.compile(r"(--|/\*|\*/)", re.IGNORECASE)

MAX_ROWS = 50


def _query_db(sql: str, params: tuple = ()) -> list[dict]:
    """Ejecuta una consulta SELECT de solo lectura con validación de seguridad."""
    # Rechaza múltiples sentencias SQL separadas por punto y coma
    stripped = sql.strip().rstrip(";")
    if ";" in stripped:
        raise ValueError("Multiple SQL statements are blocked.")
    # Rechaza comentarios SQL
    if FORBIDDEN_COMMENTS.search(sql):
        raise ValueError("SQL comments are blocked.")
    # Rechaza sentencias prohibidas (escritura y DDL)
    if FORBIDDEN_SQL.search(sql):
        raise ValueError("Only read-only SELECT queries are permitted.")
    logger.info("Tool call executed SQL: %s params=%s", sql, params)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchmany(MAX_ROWS)
        return [dict(r) for r in rows]


@mcp.tool()
def get_maintenance_alerts(status: str = "pending") -> list[dict]:
    """List fleet or equipment maintenance tasks filtered by status (pending, overdue, completed)."""
    logger.info("Tool call: get_maintenance_alerts(status=%s)", status)
    return _query_db(
        "SELECT asset_code, asset_name, maint_type, due_date, status "
        "FROM maintenance_orders WHERE status = ? ORDER BY due_date ASC",
        (status,),
    )


@mcp.tool()
def get_low_stock_items(threshold: int = 10) -> list[dict]:
    """Return inventory items at or below the given stock threshold."""
    logger.info("Tool call: get_low_stock_items(threshold=%d)", threshold)
    return _query_db(
        "SELECT sku, item_name, warehouse, quantity, reorder_level "
        "FROM inventory WHERE quantity <= ? ORDER BY quantity ASC",
        (threshold,),
    )


@mcp.tool()
def run_safe_select(sql_query: str) -> list[dict]:
    """Execute a read-only SELECT query against the ERP database (max 50 rows)."""
    logger.info("Tool call: run_safe_select")
    if not sql_query.strip().upper().startswith("SELECT"):
        raise ValueError("Query must start with SELECT.")
    return _query_db(sql_query)


if __name__ == "__main__":
    mcp.run()