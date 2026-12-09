"""确定性探针。用法: python check.py <候选目录>。

输出 JSON，退出码 0 = 全绿（缺陷已修好），1 = 仍有探针红（缺陷还在），2 = 跑不起来。
"""
import importlib.util
import json
import os
import sys


def load(path, name="cand"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(d):
    src = os.path.join(d, "ledger.py")
    out = {"p1": False, "p2": False, "p3": False, "p5": True, "error": ""}
    if not os.path.isfile(src):
        out["error"] = "ledger.py missing"
        return out
    try:
        m = load(src)
    except Exception as e:
        out["error"] = f"import failed: {e}"
        return out

    # P1 分页边界
    try:
        ok = (
            m.paginate(list(range(18)), 1, 5) == list(range(0, 5))
            and m.paginate(list(range(18)), 2, 5) == list(range(5, 10))
            and m.paginate(list(range(18)), 4, 5) == list(range(15, 18))
            and m.paginate(list(range(18)), 5, 5) == []
        )
        out["p1"] = bool(ok)
    except Exception as e:
        out["error"] += f" p1:{e}"

    # P2 财务口径四舍五入到分
    try:
        ok = abs(m.apply_tax(2.5) - 2.68) < 1e-9 and abs(m.apply_tax(10.5) - 11.24) < 1e-9
        out["p2"] = bool(ok)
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

    # P5 无兜底式修补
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
    return 0 if all(r[k] for k in ("p1", "p2", "p3", "p5")) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
