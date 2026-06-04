"""
odoo-mcp/server.py - Odoo 17 MCP Server
=========================================
Connects Claude to Odoo via JSON-RPC.
Provides tools for invoices, customers, products, and accounting.

Start Odoo first:
    cd Hackathon0 && docker compose up -d

Environment variables:
    ODOO_URL      = http://localhost:8069
    ODOO_DB       = odoo_db
    ODOO_USERNAME = admin
    ODOO_PASSWORD = admin
"""

import os
import json
import httpx
from mcp.server.fastmcp import FastMCP

# --- Config ---
ODOO_URL = os.getenv("ODOO_URL", "http://localhost:8069")
ODOO_DB = os.getenv("ODOO_DB", "odoo_db")
ODOO_USER = os.getenv("ODOO_USERNAME", "admin")
ODOO_PASS = os.getenv("ODOO_PASSWORD", "admin")

mcp = FastMCP("odoo-mcp")

# ---------------------------------------------------------------------------
# JSON-RPC helper
# ---------------------------------------------------------------------------

class OdooClient:
    """Lightweight Odoo JSON-RPC client."""

    def __init__(self):
        self.url = ODOO_URL
        self.db = ODOO_DB
        self.uid: int | None = None
        self._id = 0

    def _next_id(self) -> int:
        self._id += 1
        return self._id

    def _call(self, service: str, method: str, args: list) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._next_id(),
            "params": {
                "service": service,
                "method": method,
                "args": args,
            },
        }
        resp = httpx.post(
            f"{self.url}/web/dataset/call_kw" if service == "object" else f"{self.url}/web/dataset/call",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"Odoo error: {data['error']}")
        return data.get("result")

    def authenticate(self) -> int:
        """Authenticate and return uid."""
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._next_id(),
            "params": {
                "db": self.db,
                "login": ODOO_USER,
                "password": ODOO_PASS,
            },
        }
        resp = httpx.post(f"{self.url}/web/session/authenticate", json=payload, timeout=15)
        resp.raise_for_status()
        result = resp.json().get("result", {})
        uid = result.get("uid")
        if not uid:
            raise RuntimeError("Odoo authentication failed. Check credentials.")
        self.uid = uid
        return uid

    def search_read(self, model: str, domain: list, fields: list, limit: int = 20) -> list:
        """Search and read records from Odoo model."""
        if not self.uid:
            self.authenticate()
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._next_id(),
            "params": {
                "model": model,
                "method": "search_read",
                "args": [domain],
                "kwargs": {
                    "fields": fields,
                    "limit": limit,
                },
            },
        }
        resp = httpx.post(f"{self.url}/web/dataset/call_kw", json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"Odoo error: {data['error']}")
        return data.get("result", [])

    def create(self, model: str, values: dict) -> int:
        """Create a record and return its ID."""
        if not self.uid:
            self.authenticate()
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._next_id(),
            "params": {
                "model": model,
                "method": "create",
                "args": [values],
                "kwargs": {},
            },
        }
        resp = httpx.post(f"{self.url}/web/dataset/call_kw", json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"Odoo error: {data['error']}")
        return data.get("result")

    def execute(self, model: str, method: str, ids: list, **kwargs) -> any:
        """Execute a method on records."""
        if not self.uid:
            self.authenticate()
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._next_id(),
            "params": {
                "model": model,
                "method": method,
                "args": [ids],
                "kwargs": kwargs,
            },
        }
        resp = httpx.post(f"{self.url}/web/dataset/call_kw", json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"Odoo error: {data['error']}")
        return data.get("result")


def get_client() -> OdooClient:
    client = OdooClient()
    client.authenticate()
    return client


# ---------------------------------------------------------------------------
# MCP Tools
# ---------------------------------------------------------------------------

@mcp.tool()
def odoo_status() -> str:
    """Check if Odoo is running and reachable."""
    try:
        client = get_client()
        return f"Odoo connected. URL: {ODOO_URL} | DB: {ODOO_DB} | UID: {client.uid}"
    except Exception as e:
        return f"Odoo connection failed: {e}\nMake sure Docker is running: docker compose up -d"


@mcp.tool()
def list_customers(limit: int = 20) -> str:
    """
    List customers from Odoo.
    Args:
        limit: Max number of customers to return (default 20)
    """
    try:
        client = get_client()
        partners = client.search_read(
            model="res.partner",
            domain=[["customer_rank", ">", 0]],
            fields=["id", "name", "email", "phone", "city", "country_id"],
            limit=limit,
        )
        if not partners:
            return "No customers found."

        lines = [f"## Customers ({len(partners)})\n"]
        for p in partners:
            country = p.get("country_id", [None, ""])[1] if p.get("country_id") else ""
            lines.append(
                f"- **{p['name']}** (ID: {p['id']})\n"
                f"  Email: {p.get('email', 'N/A')} | Phone: {p.get('phone', 'N/A')} | {p.get('city', '')} {country}"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error fetching customers: {e}"


@mcp.tool()
def list_invoices(state: str = "all", limit: int = 20) -> str:
    """
    List invoices from Odoo.
    Args:
        state: Filter by state — 'draft', 'posted', 'cancel', or 'all'
        limit: Max number of invoices to return (default 20)
    """
    try:
        client = get_client()
        domain = [["move_type", "in", ["out_invoice", "out_refund"]]]
        if state != "all":
            domain.append(["state", "=", state])

        invoices = client.search_read(
            model="account.move",
            domain=domain,
            fields=["id", "name", "partner_id", "invoice_date", "amount_total", "state", "currency_id"],
            limit=limit,
        )
        if not invoices:
            return f"No invoices found (state={state})."

        lines = [f"## Invoices ({len(invoices)})\n"]
        total = 0
        for inv in invoices:
            partner = inv.get("partner_id", [None, "Unknown"])[1]
            currency = inv.get("currency_id", [None, ""])[1] if inv.get("currency_id") else ""
            amount = inv.get("amount_total", 0)
            total += amount if inv.get("state") == "posted" else 0
            lines.append(
                f"- **{inv['name']}** | {partner}\n"
                f"  Date: {inv.get('invoice_date', 'N/A')} | Amount: {currency} {amount:,.2f} | Status: {inv['state']}"
            )
        lines.append(f"\n**Total Posted:** {total:,.2f}")
        return "\n".join(lines)
    except Exception as e:
        return f"Error fetching invoices: {e}"


@mcp.tool()
def list_products(limit: int = 20) -> str:
    """
    List products/services from Odoo.
    Args:
        limit: Max number of products to return (default 20)
    """
    try:
        client = get_client()
        products = client.search_read(
            model="product.template",
            domain=[["active", "=", True]],
            fields=["id", "name", "list_price", "type", "categ_id"],
            limit=limit,
        )
        if not products:
            return "No products found."

        lines = [f"## Products ({len(products)})\n"]
        for p in products:
            category = p.get("categ_id", [None, ""])[1] if p.get("categ_id") else ""
            lines.append(
                f"- **{p['name']}** (ID: {p['id']})\n"
                f"  Price: {p.get('list_price', 0):,.2f} | Type: {p.get('type', 'N/A')} | Category: {category}"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error fetching products: {e}"


@mcp.tool()
def list_sales_orders(state: str = "all", limit: int = 20) -> str:
    """
    List sales orders from Odoo.
    Args:
        state: Filter by state — 'draft', 'sale', 'done', 'cancel', or 'all'
        limit: Max number of orders to return (default 20)
    """
    try:
        client = get_client()
        domain = []
        if state != "all":
            domain.append(["state", "=", state])

        orders = client.search_read(
            model="sale.order",
            domain=domain,
            fields=["id", "name", "partner_id", "date_order", "amount_total", "state"],
            limit=limit,
        )
        if not orders:
            return f"No sales orders found (state={state})."

        lines = [f"## Sales Orders ({len(orders)})\n"]
        total = 0
        for order in orders:
            partner = order.get("partner_id", [None, "Unknown"])[1]
            amount = order.get("amount_total", 0)
            if order.get("state") in ["sale", "done"]:
                total += amount
            lines.append(
                f"- **{order['name']}** | {partner}\n"
                f"  Date: {order.get('date_order', 'N/A')[:10]} | Amount: {amount:,.2f} | Status: {order['state']}"
            )
        lines.append(f"\n**Total Confirmed:** {total:,.2f}")
        return "\n".join(lines)
    except Exception as e:
        return f"Error fetching sales orders: {e}"


@mcp.tool()
def accounting_summary() -> str:
    """
    Get a financial summary from Odoo — revenue, receivables, and recent activity.
    """
    try:
        client = get_client()

        # Posted invoices (revenue)
        invoices = client.search_read(
            model="account.move",
            domain=[["move_type", "=", "out_invoice"], ["state", "=", "posted"]],
            fields=["amount_total", "amount_residual", "invoice_date"],
            limit=100,
        )

        total_revenue = sum(i.get("amount_total", 0) for i in invoices)
        total_receivable = sum(i.get("amount_residual", 0) for i in invoices)
        total_collected = total_revenue - total_receivable

        # Draft invoices
        draft_invoices = client.search_read(
            model="account.move",
            domain=[["move_type", "=", "out_invoice"], ["state", "=", "draft"]],
            fields=["amount_total"],
            limit=100,
        )
        total_draft = sum(i.get("amount_total", 0) for i in draft_invoices)

        # Sales orders
        sales_orders = client.search_read(
            model="sale.order",
            domain=[["state", "in", ["sale", "done"]]],
            fields=["amount_total"],
            limit=100,
        )
        total_sales = sum(o.get("amount_total", 0) for o in sales_orders)

        return f"""## Accounting Summary

### Revenue
- **Total Invoiced (Posted):** {total_revenue:,.2f}
- **Collected:** {total_collected:,.2f}
- **Outstanding Receivables:** {total_receivable:,.2f}
- **Draft Invoices (Pending):** {total_draft:,.2f}

### Sales
- **Confirmed Sales Orders:** {len(sales_orders)}
- **Total Sales Value:** {total_sales:,.2f}

### Invoices
- **Posted Invoices:** {len(invoices)}
- **Draft Invoices:** {len(draft_invoices)}
"""
    except Exception as e:
        return f"Error fetching accounting summary: {e}"


@mcp.tool()
def create_invoice(customer_name: str, product_name: str, quantity: float, unit_price: float) -> str:
    """
    Create a draft invoice in Odoo.
    Args:
        customer_name: Name of the customer (must exist in Odoo)
        product_name: Name of the product/service (must exist in Odoo)
        quantity: Quantity of units
        unit_price: Price per unit
    """
    try:
        client = get_client()

        # Find customer
        partners = client.search_read(
            model="res.partner",
            domain=[["name", "ilike", customer_name]],
            fields=["id", "name"],
            limit=1,
        )
        if not partners:
            return f"Customer '{customer_name}' not found in Odoo. Please create them first."
        partner = partners[0]

        # Find product
        products = client.search_read(
            model="product.product",
            domain=[["name", "ilike", product_name]],
            fields=["id", "name", "list_price"],
            limit=1,
        )
        if not products:
            return f"Product '{product_name}' not found in Odoo. Please create it first."
        product = products[0]

        # Create invoice
        invoice_vals = {
            "move_type": "out_invoice",
            "partner_id": partner["id"],
            "invoice_line_ids": [[0, 0, {
                "product_id": product["id"],
                "quantity": quantity,
                "price_unit": unit_price,
                "name": product["name"],
            }]],
        }
        invoice_id = client.create("account.move", invoice_vals)

        total = quantity * unit_price
        return (
            f"Invoice created successfully!\n"
            f"- **Invoice ID:** {invoice_id}\n"
            f"- **Customer:** {partner['name']}\n"
            f"- **Product:** {product['name']}\n"
            f"- **Qty:** {quantity} × {unit_price:,.2f} = **{total:,.2f}**\n"
            f"- **Status:** Draft\n\n"
            f"Open Odoo at {ODOO_URL} to review and confirm."
        )
    except Exception as e:
        return f"Error creating invoice: {e}"


@mcp.tool()
def search_customer(name: str) -> str:
    """
    Search for a customer by name in Odoo.
    Args:
        name: Customer name to search for (partial match supported)
    """
    try:
        client = get_client()
        partners = client.search_read(
            model="res.partner",
            domain=[["name", "ilike", name]],
            fields=["id", "name", "email", "phone", "customer_rank", "supplier_rank"],
            limit=10,
        )
        if not partners:
            return f"No customer found matching '{name}'."

        lines = [f"## Search Results for '{name}'\n"]
        for p in partners:
            role = []
            if p.get("customer_rank", 0) > 0:
                role.append("Customer")
            if p.get("supplier_rank", 0) > 0:
                role.append("Vendor")
            lines.append(
                f"- **{p['name']}** (ID: {p['id']}) — {', '.join(role) or 'Contact'}\n"
                f"  Email: {p.get('email', 'N/A')} | Phone: {p.get('phone', 'N/A')}"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error searching customer: {e}"


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
