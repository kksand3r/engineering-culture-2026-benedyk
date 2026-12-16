"""Тести межових випадків публічної функції `calculate_order_total`."""

from legacy.pricing import calculate_order_total


def test_empty_items_local_order_is_zero():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_zero_quantity_line_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 50, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 50.0


def test_negative_quantity_line_is_ignored():
    items = [{"price": 100, "quantity": -2}, {"price": 100, "quantity": 3}]

    assert calculate_order_total(items, "regular", None, "local") == 300.0


def test_negative_price_line_is_ignored():
    items = [{"price": -50, "quantity": 2}, {"price": 100, "quantity": 2}]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 10, "quantity": 9}]

    assert calculate_order_total(items, "regular", None, "local") == 90.0


def test_ten_items_get_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]

    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_bulk_discount_applies_per_line_not_total_quantity():
    items = [{"price": 10, "quantity": 5}, {"price": 10, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_regular_at_exact_five_hundred_gets_no_tier_discount():
    items = [{"price": 100, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_at_exact_thousand_gets_five_percent_not_ten():
    items = [{"price": 200, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_above_thousand_gets_ten_percent_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "regular", None, "local") == 1080.0


def test_vip_between_five_hundred_and_thousand_gets_ten_percent():
    items = [{"price": 200, "quantity": 3}]

    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_staff_between_five_hundred_and_thousand_gets_fifteen_percent():
    items = [{"price": 200, "quantity": 3}]

    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_above_thousand_gets_twenty_percent_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_unknown_customer_type_gets_no_tier_discount():
    items = [{"price": 300, "quantity": 4}]

    assert calculate_order_total(items, "guest", None, "local") == 1200.0


def test_welcome_promo_takes_five_percent_off():
    items = [{"price": 100, "quantity": 2}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


def test_spring_promo_at_exact_three_hundred_does_not_apply():
    items = [{"price": 100, "quantity": 3}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_above_three_hundred_subtracts_fifty():
    items = [{"price": 100, "quantity": 4}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 350.0


def test_national_delivery_at_exact_eight_hundred_costs_sixty():
    items = [{"price": 200, "quantity": 4}]

    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_international_delivery_above_eight_hundred_is_reduced_to_hundred():
    items = [{"price": 300, "quantity": 3}]

    assert calculate_order_total(items, "guest", None, "international") == 1000.0
