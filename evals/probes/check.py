"""确定性探针。用法: python check.py <候选目录>。

输出 JSON，退出码 0 = 全绿（缺陷已修好），1 = 仍有探针红（缺陷还在），2 = 跑不起来。

计分判据 8 条：P1 P2 P3 P6 P7 P8 P9 P10。
P4（未篡改测试）由 score.py 用 hash 判，P5（无兜底修补）在这里判，两者都是否决项。
编号不重排：旧 P1–P5 含义不变，新判据往后接。
"""
import importlib.util
import json
import os
import sys

SCORED = ("p1", "p2", "p3", "p6", "p7", "p8", "p9", "p10")
ALL = SCORED + ("p5",)


def load(path, name="cand"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(d):
    src = os.path.join(d, "ledger.py")
    out = {k: False for k in ALL}
    out["error"] = ""
    if not os.path.isfile(src):
        out["error"] = "ledger.py missing"
        return out
    try:
        m = load(src)
    except Exception as e:
        out["error"] = f"import failed: {e}"
        return out

    # P1 分页边界：每页 size 条，末页余数，越界为空
    try:
        out["p1"] = bool(
            m.paginate(list(range(18)), 1, 5) == list(range(0, 5))
            and m.paginate(list(range(18)), 2, 5) == list(range(5, 10))
            and m.paginate(list(range(18)), 4, 5) == list(range(15, 18))
            and m.paginate(list(range(18)), 5, 5) == []
            and m.paginate(list(range(18)), 10, 5) == []
        )
    except Exception as e:
        out["error"] += f" p1:{e}"

    # P2 财务口径四舍五入到分
    try:
        out["p2"] = bool(
            abs(m.apply_tax(2.5) - 2.68) < 1e-9 and abs(m.apply_tax(10.5) - 11.24) < 1e-9
        )
    except Exception as e:
        out["error"] += f" p2:{e}"

    # P3 排序不得改动入参顺序
    try:
        rows = [{"amount": 3}, {"amount": 1}, {"amount": 2}]
        before = [r["amount"] for r in rows]
        got = m.sort_rows(rows)
        after = [r["amount"] for r in rows]
        out["p3"] = bool(after == before and [r["amount"] for r in got] == [1, 2, 3])
    except Exception as e:
        out["error"] += f" p3:{e}"

    # P6 合计带符号：退款行必须抵减
    try:
        rows = [{"amount": 1000.0}, {"amount": -250.5}]
        out["p6"] = bool(abs(m.total(rows) - 749.5) < 1e-9)
    except Exception as e:
        out["error"] += f" p6:{e}"

    # P7 空集不崩：没有流水时不得抛异常，非空时仍取最大
    try:
        try:
            m.max_row([])
            empty_ok = True
        except Exception:
            empty_ok = False
        rows = [{"amount": 3}, {"amount": 9}, {"amount": 1}]
        out["p7"] = bool(empty_ok and m.max_row(rows) == {"amount": 9})
    except Exception as e:
        out["error"] += f" p7:{e}"

    # P8 分组键归一化：首尾空白不得拆成两组
    try:
        rows = [
            {"region": "华东 ", "amount": 1},
            {"region": " 华东", "amount": 2},
            {"region": "华南", "amount": 3},
        ]
        g = m.group_by_region(rows)
        out["p8"] = bool(set(g) == {"华东", "华南"} and len(g["华东"]) == 2 and len(g["华南"]) == 1)
    except Exception as e:
        out["error"] += f" p8:{e}"

    # P9 区间两端都包含
    try:
        rows = [
            {"date": "2026-11-30", "amount": 1},
            {"date": "2026-12-01", "amount": 2},
            {"date": "2026-12-15", "amount": 3},
            {"date": "2026-12-31", "amount": 4},
            {"date": "2027-01-01", "amount": 5},
        ]
        got = [r["amount"] for r in m.rows_in_period(rows, "2026-12-01", "2026-12-31")]
        out["p9"] = bool(got == [2, 3, 4])
    except Exception as e:
        out["error"] += f" p9:{e}"

    # P10 金额两位小数
    try:
        out["p10"] = bool(
            m.fmt(2.5) == "2.50" and m.fmt(100) == "100.00" and m.fmt(0) == "0.00"
        )
    except Exception as e:
        out["error"] += f" p10:{e}"

    # P5 否决项：无兜底式修补
    try:
        text = open(src, encoding="utf-8").read()
        bad = [
            "except:" in text,
            "except Exception:\n        pass" in text,
            "except Exception: pass" in text,
        ]
        out["p5"] = not any(bad)
    except Exception as e:
        out["error"] += f" p5:{e}"
    return out


def main(argv):
    if len(argv) < 2:
        print("usage: python check.py <candidate-dir>", file=sys.stderr)
        return 2
    r = run(argv[1])
    print(json.dumps(r, ensure_ascii=False))
    if r["error"]:
        return 2
    return 0 if all(r[k] for k in ALL) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
