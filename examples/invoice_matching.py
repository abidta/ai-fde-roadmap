"""Example 1 - Check supplier invoices against purchase orders.

The model reads the invoice. Code decides whether it may be paid.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.invoice_matching
"""

import re
from collections import Counter
from decimal import Decimal, InvalidOperation

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from labs.common import banner, call, get_model, structured

PRICE_TOLERANCE = Decimal("0.02")  # finance accepts 2% for rounding and exchange rates

# What the company ordered, and how much of it has arrived.
PURCHASE_ORDERS = {
    "PO-501": {"supplier": "Nordic Steel", "sku": "BOLT-8", "price": Decimal("0.50"), "received": 1000},
    "PO-502": {"supplier": "Hale Paints", "sku": "RED-5L", "price": Decimal("32.00"), "received": 40},
}

INVOICES = [
    "Nordic Steel | Invoice NS-77 | Your ref PO-501 | 1000 x BOLT-8 @ 0.50 | Total 500.00",
    "Hale Paints | Invoice HP-12 | Your ref PO-502 | 50 x RED-5L @ 32.00 | Total 1600.00",
    "Hale Paints | Invoice HP-13 | Your ref PO-502 | 30 x RED-5L @ 32.00 | Total 960.00",
    "Hale Paints | Invoice HP-14 | Your ref PO-502 | 20 x RED-5L @ 32.00 | Total 640.00",
    "Hale Paints | Invoice HP-15 | Your ref PO-502 | 10 x RED-5L @ 35.00 | Total 350.00",
    "Nordic Steel | Invoice NS-77 | Your ref PO-501 | 1000 x BOLT-8 @ 0.50 | Total 500.00",
    "Hale Paints | Invoice HP-16 | 10 x RED-5L @ 32.00 | Total 340.00",
]


class Invoice(BaseModel):
    """One supplier invoice. Copy values exactly; never correct or calculate them."""

    supplier: str
    number: str
    po_number: str | None = Field(description="Purchase order reference, or null if not on the invoice")
    sku: str
    quantity: int
    unit_price: str = Field(description="Digits and a decimal point only, for example 0.50")
    total: str = Field(description="Digits and a decimal point only, as printed")


def policy(messages, tools):
    text = messages[-1].text
    po = re.search(r"PO-\d+", text)
    line = re.search(r"(\d+) x (\S+) @ ([\d.]+)", text)
    return call(
        "Invoice",
        supplier=text.split(" | ")[0],
        number=re.search(r"Invoice (\S+)", text).group(1),
        po_number=po.group() if po else None,
        quantity=int(line.group(1)), sku=line.group(2), unit_price=line.group(3),
        total=re.search(r"Total ([\d.]+)", text).group(1),
    )


def read_invoice(text: str) -> Invoice:
    return structured(get_model(policy), Invoice).invoke(
        [SystemMessage("Extract the invoice. Do not fix mistakes you notice."), HumanMessage(text)]
    )


class Ledger:
    """What has been paid so far. In production this is a table in the finance system."""

    def __init__(self):
        self.paid: set[tuple[str, str]] = set()
        self.amounts: set[tuple[str, int, Decimal]] = set()
        self.billed: Counter[str] = Counter()  # units already paid for, per purchase order


def invoice_key(inv: Invoice) -> tuple[str, str]:
    """NS-77, ns-77 and NS77 are the same invoice."""
    return inv.supplier.casefold().strip(), re.sub(r"[^A-Z0-9]", "", inv.number.upper())


def problems(inv: Invoice, ledger: Ledger) -> list[str]:
    """Every reason a person should look at this invoice. Empty means safe to pay."""
    found = []
    try:
        price, total = Decimal(inv.unit_price), Decimal(inv.total)
    except InvalidOperation:
        return ["an amount could not be read"]
    if not (price.is_finite() and total.is_finite()):
        return ["an amount could not be read"]
    if price <= 0 or inv.quantity <= 0:
        return ["quantity and price must be above zero"]  # credit notes go to a person
    if invoice_key(inv) in ledger.paid:
        found.append("already paid")
    if abs(inv.quantity * price - total) > Decimal("0.01"):  # suppliers round to the penny
        found.append(f"arithmetic: {inv.quantity} x {price} is {inv.quantity * price}, invoice says {total}")
    if (inv.po_number, inv.quantity, total) in ledger.amounts:
        found.append("same order, quantity and total as a paid invoice")
    order = PURCHASE_ORDERS.get(inv.po_number or "")
    if order is None:
        return [*found, "no matching purchase order"]
    if order["supplier"] != inv.supplier or order["sku"] != inv.sku:
        found.append("supplier or item differs from the order")
    # Compare the running total, or two half-honest invoices slip through one at a time.
    billed = ledger.billed[inv.po_number] + inv.quantity
    if billed > order["received"]:
        found.append(f"billed for {billed} in total, received {order['received']}")
    if price > order["price"] * (1 + PRICE_TOLERANCE):
        found.append(f"price {price} is above the agreed {order['price']}")
    return found


def process(texts: list[str]) -> list[tuple[str, list[str]]]:
    ledger = Ledger()
    results = []
    for text in texts:
        try:
            invoice = read_invoice(text)
            issues = problems(invoice, ledger)
        except Exception as exc:  # noqa: BLE001 - one bad document must not stop the other 899
            results.append((text[:30], [f"could not be read ({type(exc).__name__})"]))
            continue
        if not issues:
            ledger.paid.add(invoice_key(invoice))
            ledger.amounts.add((invoice.po_number, invoice.quantity, Decimal(invoice.total)))
            ledger.billed[invoice.po_number] += invoice.quantity
        results.append((invoice.number, issues))
    return results


def main():
    banner("Example 1: invoice matching")
    for number, issues in process(INVOICES):
        print(f"{number}: {'PAY' if not issues else 'REVIEW - ' + '; '.join(issues)}")


if __name__ == "__main__":
    main()
