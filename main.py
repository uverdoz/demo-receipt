from dataclasses import dataclass
from typing import Optional
from collections import Counter
import json


@dataclass
class Ticket:
    kind: str  # "passenger" или "baggage"
    price: float
    refund_amount: Optional[float] = None


def build_income_payload(receipt_id: int, tickets: list[Ticket], user_email: str) -> dict:
    """Формируем JSON для прихода (income)"""
    passenger_tickets = [t for t in tickets if t.kind == "passenger"]
    baggage_tickets = [t for t in tickets if t.kind == "baggage"]

    # группируем пассажирские по цене
    price_to_quantity = Counter(t.price for t in passenger_tickets)

    items = []

    for price, quantity in price_to_quantity.items():
        items.append(
            {
                "Description": "Билет на автобус",
                "Price": int(round(price * 100)),
                "Qty": quantity,
                "Tax": 0,
                "PaymentItem": 4,
                "PaymentType": 4,
            }
        )

    if baggage_tickets:
        items.append(
            {
                "Description": "Багажный билет",
                "Price": int(round(baggage_tickets[0].price * 100)),
                "Qty": len(baggage_tickets),
                "Tax": 0,
                "PaymentItem": 4,
                "PaymentType": 4,
            }
        )

    return {
        "requestId": receipt_id,
        "method": "income",
        "params": {
            "Cashier": {"Name": "Demo Cashier"},
            "Persona": {"Email": user_email},
            "SendCheck": "Email",
            "DocItems": items,
            "SumTypePayment": 2,
        },
    }


def build_refund_payload(receipt_id: int, tickets: list[Ticket], user_email: str) -> dict:
    """Формируем JSON для возврата (refund)"""
    passenger_tickets = [t for t in tickets if t.kind == "passenger"]
    baggage_tickets = [t for t in tickets if t.kind == "baggage"]

    refund_to_quantity = Counter(t.refund_amount for t in passenger_tickets)

    items = []

    for refund_amount, quantity in refund_to_quantity.items():
        items.append(
            {
                "Description": "Билет на автобус",
                "Price": int(round(refund_amount * 100)),
                "Qty": quantity,
                "Tax": 0,
                "PaymentItem": 4,
                "PaymentType": 4,
            }
        )

    if baggage_tickets:
        items.append(
            {
                "Description": "Багажный билет",
                "Price": int(round(baggage_tickets[0].refund_amount * 100)),
                "Qty": len(baggage_tickets),
                "Tax": 0,
                "PaymentItem": 4,
                "PaymentType": 4,
            }
        )

    return {
        "requestId": receipt_id,
        "method": "income_return",
        "params": {
            "Cashier": {"Name": "Demo Cashier"},
            "Persona": {"Email": user_email},
            "SendCheck": "Email",
            "DocItems": items,
            "SumTypePayment": 2,
        },
    }


if __name__ == "__main__":
    # демо-данные
    tickets = [
        Ticket(kind="passenger", price=500.0),
        Ticket(kind="passenger", price=500.0),
        Ticket(kind="baggage", price=200.0),
    ]
    receipt_id = 123
    user_email = "user@example.com"

    print("=== Income (приход) ===")
    print(json.dumps(build_income_payload(receipt_id, tickets, user_email), ensure_ascii=False, indent=2))

    print("\n=== Refund (возврат) ===")
    for t in tickets:
        t.refund_amount = t.price - 50.0
    print(json.dumps(build_refund_payload(receipt_id, tickets, user_email), ensure_ascii=False, indent=2))
