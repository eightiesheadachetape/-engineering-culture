"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_SPEND_THRESHOLD = 1000
MID_SPEND_THRESHOLD = 500

CUSTOMER_DISCOUNT_RATES: dict[str, tuple[float, float]] = {
    # (знижка при сумі > HIGH_SPEND_THRESHOLD, знижка при сумі > MID_SPEND_THRESHOLD)
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05

SPRING_PROMO_CODE = "SPRING"
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_HIGH_SPEND_FEE = 100
INTERNATIONAL_STANDARD_FEE = 150

PRICE_DECIMALS = 2


def _calculate_items_subtotal(items: list[dict]) -> float:
    subtotal = 0.0
    for item in items:
        quantity = item["quantity"]
        price = item["price"]
        if quantity <= 0 or price <= 0:
            continue

        line_total = price * quantity
        if quantity >= BULK_QUANTITY_THRESHOLD:
            line_total *= 1 - BULK_DISCOUNT_RATE

        subtotal += line_total
    return subtotal


def _apply_customer_discount(total: float, customer_type: str) -> float:
    rates = CUSTOMER_DISCOUNT_RATES.get(customer_type)
    if rates is None:
        return total

    high_rate, mid_rate = rates
    if total > HIGH_SPEND_THRESHOLD:
        return total * (1 - high_rate)
    if total > MID_SPEND_THRESHOLD:
        return total * (1 - mid_rate)
    return total


def _apply_promo_codes(total: float, promo_code: str | None) -> float:
    if promo_code == WELCOME_PROMO_CODE:
        total *= 1 - WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        total -= SPRING_DISCOUNT_AMOUNT
    return total


def _calculate_delivery_fee(total: float, region: str) -> int:
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_HIGH_SPEND_FEE
    return INTERNATIONAL_STANDARD_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_codes(total, promo_code)
    total += _calculate_delivery_fee(total, region)

    if total < 0:
        total = 0

    return round(total, PRICE_DECIMALS)
