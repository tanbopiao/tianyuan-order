"""天元秩序 v0.1 自测与回归。

运行：python3 test_tianyuan.py
覆盖：锚校验、规则判定、无锚违序、秩序册链式哈希、篡改现形、回放。
"""

from __future__ import annotations

import sys

from tianyuan_order import Anchor, Ledger, Order, Rule

PASS = 0
FAIL = 0


def check(name: str, cond: bool) -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS {name}")
    else:
        FAIL += 1
        print(f"  FAIL {name}")


def build_order() -> Order:
    """构建示例秩序：两个锚、三条规则。"""
    order = Order()
    order.set_anchor(Anchor("命名锚", "凡登场角色必须有非空名称"))
    order.set_anchor(Anchor("阵营锚", "凡登场角色必须归属已知阵营"))
    order.add_rule(Rule(
        "名称非空", "命名锚",
        lambda s: (bool(str(s.get("name", "")).strip()), "名称为空" if not str(s.get("name", "")).strip() else "有名称")))
    order.add_rule(Rule(
        "阵营已知", "阵营锚",
        lambda s: (s.get("faction") in {"昆仑", "蓬莱"}, f"未知阵营: {s.get('faction')!r}")))
    order.add_rule(Rule(
        "称号非保留字", "命名锚",
        lambda s: (s.get("title") != "界主", "保留称号不可用" if s.get("title") == "界主" else "称号可用")))
    return order


def main() -> int:
    print("== 天元秩序 v0.1 自测 ==")

    # 1. 锚构造校验
    try:
        Anchor("", "x")
        check("空名锚应拒绝", False)
    except ValueError:
        check("空名锚应拒绝", True)

    # 2. 规则必须挂锚
    order = build_order()
    try:
        order.add_rule(Rule("野规则", "不存在的锚", lambda s: (True, "")))
        check("野规则应拒绝", False)
    except ValueError:
        check("野规则应拒绝", True)

    # 3. 合序
    r = order.adjudicate({"scope": "命名锚", "name": "青圭", "title": "执枢"})
    check("合序判定", r["verdict"] == "合序" and not r["violations"])

    # 4. 违序：名称为空
    r = order.adjudicate({"scope": "命名锚", "name": "", "title": "执枢"})
    check("空名违序", r["verdict"] == "违序" and any("名称为空" in v for v in r["violations"]))

    # 5. 违序：保留称号
    r = order.adjudicate({"scope": "命名锚", "name": "青圭", "title": "界主"})
    check("保留称号违序", r["verdict"] == "违序" and any("保留" in v for v in r["violations"]))

    # 6. 无锚可依
    r = order.adjudicate({"scope": "不存在的锚", "name": "x"})
    check("无锚违序", r["verdict"] == "违序" and any("无锚可依" in v for v in r["violations"]))

    # 7. 规则内部异常＝违序不静默
    order2 = Order()
    order2.set_anchor(Anchor("测试锚", "测试"))
    order2.add_rule(Rule("炸规则", "测试锚", lambda s: 1 / 0))
    r = order2.adjudicate({"scope": "测试锚"})
    check("规则异常违序", r["verdict"] == "违序" and any("异常" in v for v in r["violations"]))

    # 8. 秩序册：留痕与覆盘
    ledger = Ledger()
    for stmt in ({"scope": "命名锚", "name": "青圭", "title": "执枢"},
                 {"scope": "命名锚", "name": "", "title": "执枢"},
                 {"scope": "阵营锚", "name": "青圭", "faction": "昆仑"}):
        ledger.record(stmt, order.adjudicate(stmt))
    ok, n = ledger.verify()
    check("秩序册覆盘通过", ok and n == 3)

    # 9. 篡改现形
    ledger.entries[1]["verdict"] = "合序"  # 篡改历史裁决
    ok, at = ledger.verify()
    check("篡改现形", not ok and at == 1)

    # 10. 回放
    replayed = ledger.replay(upto=2)
    check("回放截断", len(replayed) == 2)

    # 回归：道德经式三连问（示例世界观）
    print("== 回归：示例世界观三连问 ==")
    cases = [
        ({"scope": "命名锚", "name": "玄圭", "title": "使者"}, "合序"),
        ({"scope": "阵营锚", "name": "玄圭", "faction": "归墟"}, "违序"),
        ({"scope": "命名锚", "name": "玄圭", "title": "界主"}, "违序"),
    ]
    for stmt, expect in cases:
        r = order.adjudicate(stmt)
        check(f"{expect}: {stmt.get('name')}/{stmt.get('title', stmt.get('faction'))}",
              r["verdict"] == expect)

    print(f"\n结果：PASS {PASS} / FAIL {FAIL}")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
