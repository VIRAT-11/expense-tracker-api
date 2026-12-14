from expense_api import is_valid_amount, build_by_category


def test_positive_amount_is_valid():
    assert is_valid_amount(50)


def test_zero_is_not_valid():
    assert not is_valid_amount(0)


def test_negative_amount_is_not_valid():
    assert not is_valid_amount(-10)


def test_build_by_category():
    rows = [
        {"category": "Food", "total": 135},
        {"category": "Travel", "total": 20},
    ]
    assert build_by_category(rows) == {"Food": 135, "Travel": 20}