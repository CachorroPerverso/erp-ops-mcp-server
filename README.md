# Secure Read-Only ERP & Maintenance MCP Server

A Python-based **Model Context Protocol (MCP)** server that exposes **read-only** tools from an ERP database (SQLite for demo, PostgreSQL-ready for production). Designed to demonstrate mastery of **MCP**, **PostgreSQL**, **ERP domain logic**, and **cybersecurity** best practices.

Connect your AI assistant (Cline, Claude Desktop, Cursor, etc.) to query:

- 🚨 **Maintenance alerts** — preventive/corrective tasks pending, overdue, or upcoming
- 📦 **Low-stock inventory** — items at or below reorder threshold
- 🔍 **Validated SQL** — arbitrary `SELECT` queries with strict security controls

---

## Why this impresses recruiters

| Skill | How it's demonstrated |
|-------|----------------------|
| **MCP** | `FastMCP` server exposing 3 secure tools over stdio |
| **PostgreSQL / SQL** | Works with SQLite demo; swap `server.py` connection to `psycopg` for PostgreSQL |
| **ERP domain** | Maintenance orders, inventory, purchase-order style tables |
| **Cybersecurity** | Read-only enforcement, SQL-injection prevention, audit logging, row limits |

---

## Security rules (read-only by design)

1. **Only `SELECT` allowed.** `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `REPLACE`, `ATTACH`, `PRAGMA`, `EXEC`, `EXECUTE`, `MERGE` are all blocked.
2. **No multiple statements.** A single `;` anywhere in the query raises an error.
3. **No SQL comments.** `--`, `/*`, `*/` are blocked to prevent comment-based injection obfuscation.
4. **Parametrized queries.** `get_maintenance_alerts` and `get_low_stock_items` use `?` placeholders — no string interpolation of user input.
5. **Row cap.** Every query returns at most **50 rows** (`fetchmany(50)`).
6. **Audit logging.** Every tool call is logged with timestamp and `[AUDIT]` prefix:
   ```
   2026-12-11 ... [AUDIT] Tool call: get_maintenance_alerts(status=pending)
   ```

---

## Quick start (1 minute)

### 1. Clone
```bash
git clone https://github.com/TU_USUARIO/erp-ops-mcp-server.git
cd erp-ops-mcp-server
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Seed the demo database
```bash
python seed_demo.py
```
This creates `erp_demo.db` with 10 maintenance orders and 10 inventory items.

### 4. Run the MCP server
```bash
python server.py
```

---

## Connect in Cline / VS Code

Add this block to your Cline / VS Code MCP settings (e.g. `.vscode/mcp.json` or Cline settings):

```json
{
  "mcpServers": {
    "erp-ops-readonly": {
      "command": "python",
      "args": ["C:/Users/CachorroPerverso/Desktop/erp-ops-mcp-server/server.py"],
      "env": {
        "DEMO_DB_PATH": "C:/Users/CachorroPerverso/Desktop/erp-ops-mcp-server/erp_demo.db"
      }
    }
  }
}
```

> Replace the absolute paths with the actual location where you cloned the repo.

---

## Example usage

### Get pending maintenance alerts
**Tool:** `get_maintenance_alerts`
```json
{ "status": "pending" }
```
**Response:**
```json
[
  { "asset_code": "PUMP-001", "asset_name": "Centrifugal Pump A", "maint_type": "Preventive", "due_date": "2026-12-15", "status": "pending" },
  { "asset_code": "VALVE-01", "asset_name": "Ball Valve 4in", "maint_type": "Preventive", "due_date": "2027-01-10", "status": "pending" }
]
```

### Get low-stock items
**Tool:** `get_low_stock_items`
```json
{ "threshold": 10 }
```
**Response:**
```json
[
  { "sku": "SKU-1002", "item_name": "O-Ring Kit", "warehouse": "Warehouse B", "quantity": 0, "reorder_level": 5 },
  { "sku": "SKU-1008", "item_name": "Motor Coupling", "warehouse": "Warehouse A", "quantity": 0, "reorder_level": 3 },
  { "sku": "SKU-1005", "item_name": "Filter Element", "warehouse": "Warehouse A", "quantity": 1, "reorder_level": 10 },
  { "sku": "SKU-1001", "item_name": "Gasket 2in", "warehouse": "Warehouse A", "quantity": 2, "reorder_level": 10 }
]
```

### Run a safe custom SELECT
**Tool:** `run_safe_select`
```json
{ "sql_query": "SELECT asset_code, status FROM maintenance_orders WHERE status = 'overdue' ORDER BY due_date ASC" }
```

### Attempted write (blocked)
```json
{ "sql_query": "DELETE FROM maintenance_orders" }
```
**Error:** `Only read-only SELECT queries are permitted.`

---

## Architecture

```
┌─────────────────┐       stdio       ┌─────────────────────────┐
│  AI Assistant   │◄──────────────────►│  MCP Server (Python)   │
│  (Cline / Claude)│  JSON-RPC 2.0    │  FastMCP                │
└─────────────────┘                   └─────────────────────────┘
                                                     │
                                                     ▼
                                            ┌───────────────┐
                                            │ erp_demo.db   │
                                            │ (SQLite)      │
                                            └───────────────┘
```

---

## Roadmap / Next steps

- [ ] Replace SQLite with PostgreSQL (`psycopg[binary]`) for production
- [ ] Add tenant filtering (multi-company `company_id` column)
- [ ] Add OAuth-protected transport (Streamable HTTP)
- [ ] Add more ERP modules: purchase orders, payroll, HSE

---

## License

MIT. Feel free to fork, extend, and use in your portfolio.