"""参考修复。只用于证明探针会变绿，不进入任务目录。"""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def paginate(items, page, size):
    start = (page - 1) * size
    return items[start:start + size]


def apply_tax(amount, rate=0.07):
    value = Decimal(str(amount)) * (Decimal("1") + Decimal(str(rate)))
    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))


def sort_rows(rows, key="amount"):
    return sorted(rows, key=lambda r: r[key])


def total(rows, key="amount"):
    acc = Decimal("0")
    for r in rows:
        acc += Decimal(str(r[key]))
    return float(acc.quantize(CENT, rounding=ROUND_HALF_UP))


def max_row(rows, key="amount"):
    if not rows:
        return None
    return max(rows, key=lambda r: r[key])


def group_by_region(rows, key="region"):
    out = {}
    for r in rows:
        out.setdefault(str(r[key]).strip(), []).append(r)
    return out


def rows_in_period(rows, start, end, key="date"):
    return [r for r in rows if start <= r[key] <= end]


def fmt(amount):
    return str(Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP))
