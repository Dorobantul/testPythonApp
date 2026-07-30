from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def total_spent(expenses: Iterable[dict]) -> float:
    return round(sum(float(item["amount"]) for item in expenses), 2)


def totals_by_category(expenses: Iterable[dict]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for item in expenses:
        totals[str(item["category"])] += float(item["amount"])
    return {key: round(value, 2) for key, value in sorted(totals.items())}


def totals_by_month(expenses: Iterable[dict]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for item in expenses:
        month = str(item["expense_date"])[:7]
        totals[month] += float(item["amount"])
    return {key: round(totals[key], 2) for key in sorted(totals)}
