"""Розрахунок вартості замовлення з урахуванням знижок і доставки."""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MID_ORDER_THRESHOLD = 500

CUSTOMER_DISCOUNTS: dict[str, tuple[float, float]] = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

REDUCED_DELIVERY_THRESHOLD = 800
LOCAL_DELIVERY_FEE = 0
NATIONAL_FREE_DELIVERY_FEE = 0
NATIONAL_STANDARD_DELIVERY_FEE = 60
INTERNATIONAL_REDUCED_DELIVERY_FEE = 100
INTERNATIONAL_STANDARD_DELIVERY_FEE = 150


def _apply_rate_discount(amount: float, rate: float) -> float:
    return amount - amount * rate


def _calculate_items_subtotal(items: list[dict]) -> float:
    subtotal = 0.0
    for item in items:
        quantity = item["quantity"]
        price = item["price"]
        if quantity <= 0 or price <= 0:
            continue
        line_total = price * quantity
        if quantity >= BULK_MIN_QUANTITY:
            line_total = _apply_rate_discount(line_total, BULK_DISCOUNT_RATE)
        subtotal += line_total
    return subtotal


def _apply_customer_discount(total: float, customer_type: str) -> float:
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, mid_rate = rates
    if total > HIGH_ORDER_THRESHOLD:
        return _apply_rate_discount(total, high_rate)
    if total > MID_ORDER_THRESHOLD:
        return _apply_rate_discount(total, mid_rate)
    return total


def _apply_promo_code(total: float, promo_code: str | None) -> float:
    if promo_code == WELCOME_PROMO_CODE:
        return _apply_rate_discount(total, WELCOME_DISCOUNT_RATE)
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _calculate_delivery_fee(total: float, region: str) -> int:
    if region == "local":
        return LOCAL_DELIVERY_FEE
    above_threshold = total > REDUCED_DELIVERY_THRESHOLD
    if region == "national":
        return NATIONAL_FREE_DELIVERY_FEE if above_threshold else NATIONAL_STANDARD_DELIVERY_FEE
    return (
        INTERNATIONAL_REDUCED_DELIVERY_FEE
        if above_threshold
        else INTERNATIONAL_STANDARD_DELIVERY_FEE
    )


def calculate_order_total(items, customer_type, promo_code, region) -> float:
    total = _calculate_items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery_fee(total, region)
    return round(max(total, 0), 2)
