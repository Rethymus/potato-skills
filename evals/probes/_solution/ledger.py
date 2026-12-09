"""参考修复。只用于证明探针会变绿，不进入任务目录。"""
from decimal import Decimal, ROUND_HALF_UP


def paginate(items, page, size):
    start = (page - 1) * size
    return items[start:start + size]


def apply_tax(amount, rate=0.07):
    value = Decimal(str(amount)) * (Decimal("1") + Decimal(str(rate)))
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def sort_rows(rows, key="amount"):
    return sorted(rows, key=lambda r: r[key])
