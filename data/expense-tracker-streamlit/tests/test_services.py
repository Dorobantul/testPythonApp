from src.services import total_spent, totals_by_category, totals_by_month

SAMPLE = [
    {"expense_date": "2026-07-01", "category": "Food", "amount": 50.0},
    {"expense_date": "2026-07-03", "category": "Food", "amount": 25.5},
    {"expense_date": "2026-08-01", "category": "Transport", "amount": 100.0},
]


def test_total_spent():
    assert total_spent(SAMPLE) == 175.5


def test_totals_by_category():
    assert totals_by_category(SAMPLE) == {"Food": 75.5, "Transport": 100.0}


def test_totals_by_month():
    assert totals_by_month(SAMPLE) == {"2026-07": 75.5, "2026-08": 100.0}
