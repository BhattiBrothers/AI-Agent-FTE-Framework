# Create Invoice Skill

Odoo mein customer ke liye invoice create karo via MCP — bina Odoo UI khole.

## Usage

```
/create-invoice [customer] [product] [quantity] [price]
```

Examples:
```
/create-invoice
/create-invoice "Ahmed Khan" "Web Development" 1 150000
/create-invoice "Sara Ahmed" "Monthly Retainer" 1 50000
```

## Steps To Follow

### Step 1: Details Collect Karo

Agar user ne sab details nahi diye, poochhke confirm karo:
- **Customer name** (Odoo mein exist karna chahiye)
- **Product/Service name** (Odoo mein exist karna chahiye)
- **Quantity**
- **Unit price**

### Step 2: Customer Verify Karo

`search_customer` MCP tool use karo:
```
search_customer(name="Ahmed Khan")
```

Agar nahi mila → user ko batao ke pehle Odoo mein customer create kare: `http://localhost:8069`

### Step 3: Invoice Create Karo

`create_invoice` MCP tool use karo:
```
create_invoice(
    customer_name="Ahmed Khan",
    product_name="Web Development",
    quantity=1,
    unit_price=150000
)
```

### Step 4: Confirmation

Invoice create hone ke baad:
- Invoice ID batao
- Total amount confirm karo
- Odoo link batao: `http://localhost:8069/odoo/accounting`
- Batao ke invoice abhi **Draft** hai — confirm karne ke liye Odoo open karo

### Step 5: Log Karo

`Logs/ACTIVITY_[date].md` mein append karo:
```
- [HH:MM] Invoice created: [Customer] — [Amount] (Invoice ID: X)
```

## Notes

- Invoice **Draft** state mein create hoti hai — Odoo mein manually confirm (post) karni hogi
- Odoo running hona chahiye: `docker compose up -d`
- MCP tool `odoo_status` se check karo connection
- Existing customers/products tab tak kaam karenge jab tak Odoo mein hain
