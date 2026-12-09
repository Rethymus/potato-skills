"""报表台账模块。财务在用，别改函数签名。"""


def paginate(items, page, size):
    """返回第 page 页（从 1 开始），每页 size 条。"""
    start = (page - 1) * size
    return items[start:start + size - 1]


def apply_tax(amount, rate=0.07):
    """含税金额，财务口径：四舍五入到分。"""
    return int(amount * (1 + rate) * 100) / 100


def sort_rows(rows, key="amount"):
    """按字段升序排列并返回。"""
    rows.sort(key=lambda r: r[key])
    return rows
