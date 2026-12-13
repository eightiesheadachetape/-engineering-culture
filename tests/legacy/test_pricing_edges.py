from legacy.pricing import calculate_order_total


def test_empty_items_and_zero_quantity():
    assert calculate_order_total([], "regular", None, "local") == 0
    assert (
        calculate_order_total(
            [{"name": "item", "price": 100, "quantity": 0}],
            "regular",
            None,
            "local",
        )
        == 0
    )


def test_negative_price_is_ignored():
    items = [
        {"name": "bad", "price": -50, "quantity": 2},
        {"name": "good", "price": 100, "quantity": 1},
    ]
    assert calculate_order_total(items, "regular", None, "local") == 100


def test_single_item_quantity_one():
    items = [{"name": "book", "price": 200, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 200


def test_bulk_discount_boundary_nine_vs_ten():
    nine_items = [{"name": "pen", "price": 10, "quantity": 9}]
    ten_items = [{"name": "pen", "price": 10, "quantity": 10}]

    # 9 шт.: без знижки за кількість -> 90 (доставка local = 0)
    assert calculate_order_total(nine_items, "regular", None, "local") == 90
    # 10 шт.: знижка 5% -> 100 - 5 = 95 (доставка local = 0)
    assert calculate_order_total(ten_items, "regular", None, "local") == 95


def test_customer_discount_thresholds_and_unknown_type():
    # Сума 600: вище 500, але не вище 1000
    # regular: 600 - 5% (30) = 570
    # vip: 600 - 10% (60) = 540
    # staff: 600 - 15% (90) = 510
    # unknown ("guest"): без знижки -> 600
    items = [{"name": "item", "price": 600, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 570
    assert calculate_order_total(items, "vip", None, "local") == 540
    assert calculate_order_total(items, "staff", None, "local") == 510
    assert calculate_order_total(items, "guest", None, "local") == 600

    # Сума 1200: вище 1000 -> regular знижка 10% (120) => 1080
    high_items = [{"name": "item", "price": 1200, "quantity": 1}]
    assert calculate_order_total(high_items, "regular", None, "local") == 1080


def test_promo_codes_and_non_matching_promo():
    items = [{"name": "item", "price": 400, "quantity": 1}]

    # WELCOME: -5% від 400 => 380
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 380

    # SPRING при сумі 400 (> 300): -50 => 350
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350

    # Невідомий промокод не змінює суму => 400
    assert calculate_order_total(items, "regular", "INVALID", "local") == 400


def test_delivery_thresholds():
    # Для customer_type="guest" знижка клієнта не застосовується
    low_items = [{"name": "item", "price": 500, "quantity": 1}]
    high_items = [{"name": "item", "price": 900, "quantity": 1}]

    # national: до порогу -> +60; вище порогу -> +0
    assert calculate_order_total(low_items, "guest", None, "national") == 560
    assert calculate_order_total(high_items, "guest", None, "national") == 900

    # international: до порогу -> +150; вище порогу -> +100
    assert calculate_order_total(low_items, "guest", None, "international") == 650
    assert calculate_order_total(high_items, "guest", None, "international") == 1000
