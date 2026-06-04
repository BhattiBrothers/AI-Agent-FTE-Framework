# Odoo MCP Server

Odoo 17 ERP integration for Claude Code via JSON-RPC and Model Context Protocol (MCP).

## Tools

| Tool | Description |
|------|-------------|
| `odoo_status()` | Check if Odoo is running and reachable |
| `list_customers(limit)` | List customers from Odoo |
| `list_invoices(state, limit)` | List invoices (filter: draft/posted/cancel/all) |
| `list_products(limit)` | List products and services |
| `list_sales_orders(state, limit)` | List sales orders |
| `accounting_summary()` | Revenue, receivables, and totals |
| `create_invoice(customer, product, qty, price)` | Create draft invoice |
| `search_customer(name)` | Search customer by name |

## Setup

### 1. Start Odoo (Docker)

```powershell
cd Hackathon0
docker compose up -d
```

Open `http://localhost:8069` → create database → set up company.

### 2. Install Dependencies

```powershell
cd mcp-servers/odoo-mcp
uv sync
```

### 3. Configure

Registered in `AI_Employee_Vault/.mcp.json`:

```json
{
  "mcpServers": {
    "odoo": {
      "command": "python",
      "args": ["C:\\...\\mcp-servers\\odoo-mcp\\server.py"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "odoo_db",
        "ODOO_USERNAME": "admin",
        "ODOO_PASSWORD": "admin"
      }
    }
  }
}
```

## Usage in Claude Code

```
/accounting-audit       → pulls all financial data
/create-invoice         → creates draft invoice in Odoo
/ceo-briefing           → includes Odoo summary
```

## Notes

- Odoo must be running via Docker before using any tools
- Invoices are created as **Draft** — confirm them manually in Odoo UI
- Change default `admin` password after first Odoo setup
- JSON-RPC communicates on `localhost:8069` only (not exposed to internet)
