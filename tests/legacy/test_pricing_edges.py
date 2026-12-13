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
    assert (
        calculate_order_total(
            [{"name": "item", "price": 100, "quantity": -2}],
            "regular",
            None,
            "local",
        )
        == 0
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 0, "quantity": 5}],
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

    assert calculate_order_total(nine_items, "regular", None, "local") == 90
    assert calculate_order_total(ten_items, "regular", None, "local") == 95


def test_customer_discount_thresholds_and_unknown_type():
    items = [{"name": "item", "price": 600, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 570
    assert calculate_order_total(items, "vip", None, "local") == 540
    assert calculate_order_total(items, "staff", None, "local") == 510
    assert calculate_order_total(items, "guest", None, "local") == 600

    high_items = [{"name": "item", "price": 1200, "quantity": 1}]
    assert calculate_order_total(high_items, "regular", None, "local") == 1080


def test_customer_discount_exact_thresholds():
    assert (
        calculate_order_total(
            [{"name": "item", "price": 500, "quantity": 1}],
            "regular",
            None,
            "local",
        )
        == 500
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 500, "quantity": 1}],
            "vip",
            None,
            "local",
        )
        == 500
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 500, "quantity": 1}],
            "staff",
            None,
            "local",
        )
        == 500
    )

    assert (
        calculate_order_total(
            [{"name": "item", "price": 1000, "quantity": 1}],
            "regular",
            None,
            "local",
        )
        == 950
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 1000, "quantity": 1}],
            "vip",
            None,
            "local",
        )
        == 900
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 1000, "quantity": 1}],
            "staff",
            None,
            "local",
        )
        == 850
    )


def test_promo_codes_and_non_matching_promo():
    items = [{"name": "item", "price": 400, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 380
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350
    assert calculate_order_total(items, "regular", "INVALID", "local") == 400


def test_spring_promo_exact_minimum_threshold():
    at_min = [{"name": "item", "price": 300, "quantity": 1}]
    above_min = [{"name": "item", "price": 301, "quantity": 1}]

    assert calculate_order_total(at_min, "guest", "SPRING", "local") == 300
    assert calculate_order_total(above_min, "guest", "SPRING", "local") == 251


def test_total_never_below_zero():
    small_item = [{"name": "item", "price": 10, "quantity": 1}]
    assert calculate_order_total(small_item, "guest", None, "local") >= 0


def test_delivery_thresholds():
    low_items = [{"name": "item", "price": 500, "quantity": 1}]
    high_items = [{"name": "item", "price": 900, "quantity": 1}]

    assert calculate_order_total(low_items, "guest", None, "national") == 560
    assert calculate_order_total(high_items, "guest", None, "national") == 900

    assert calculate_order_total(low_items, "guest", None, "international") == 650
    assert calculate_order_total(high_items, "guest", None, "international") == 1000


def test_delivery_exact_threshold_and_regions():
    assert (
        calculate_order_total(
            [{"name": "item", "price": 800, "quantity": 1}],
            "guest",
            None,
            "national",
        )
        == 860
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 801, "quantity": 1}],
            "guest",
            None,
            "national",
        )
        == 801
    )

    assert (
        calculate_order_total(
            [{"name": "item", "price": 800, "quantity": 1}],
            "guest",
            None,
            "international",
        )
        == 950
    )
    assert (
        calculate_order_total(
            [{"name": "item", "price": 801, "quantity": 1}],
            "guest",
            None,
            "international",
        )
        == 901
    )


def test_delivery_regions_and_unknown_region():
    items = [{"name": "item", "price": 400, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 400
    assert calculate_order_total(items, "guest", None, "national") == 460
    assert calculate_order_total(items, "guest", None, "international") == 550
    assert calculate_order_total(items, "guest", None, "unknown") == 550


def test_promo_combined_with_delivery_threshold():
    at_threshold_items = [{"name": "item", "price": 850, "quantity": 1}]
    assert calculate_order_total(at_threshold_items, "guest", "SPRING", "national") == 860

    above_threshold_items = [{"name": "item", "price": 900, "quantity": 1}]
    assert calculate_order_total(above_threshold_items, "guest", "SPRING", "national") == 850


def test_high_spend_vip_and_staff_discounts():
    items = [{"name": "item", "price": 1200, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 1020.0
    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_mixed_quantities_and_decimal_rounding():
    items = [
        {"name": "bulk", "price": 19.99, "quantity": 10},
        {"name": "single", "price": 10.50, "quantity": 1},
    ]
    assert calculate_order_total(items, "regular", None, "local") == 200.4
