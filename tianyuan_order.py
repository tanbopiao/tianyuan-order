"""天元秩序 · 中心基准与规则次序（Tianyuan Order）。

命名道统映射：
- 天元（tianyuan）＝棋盘正中之星，原点、中心基准——一切秩序以它为参照。
- 秩序（order）＝规则与次序——规则成序、序可校验、违序可指。

逻辑本体：一个世界观要保持自洽，需要 (1) 一个公认的中心基准（天元），
(2) 一组从基准出发可判定的规则（序），(3) 对任何陈述给出「合序/违序」
的裁决，且裁决本身可复算。

架构（自命名推出）：
- 天元锚（anchor）＝中心基准：世界观的核心不变量，唯一且可校验。
- 序则（rule）＝从锚出发的判定规则：每条规则声明它守护哪一锚。
- 秩序裁决（adjudicate）＝对陈述逐规则校验，输出合序/违序与违序原因。
- 秩序册（ledger）＝裁决留痕：追加写、带链式哈希，篡改可发现（覆盘重算）。

纯标准库，Python >= 3.10。
"""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any

__version__ = "0.1.0"

# ---------------------------------------------------------------------------
# 天元锚：中心基准
# ---------------------------------------------------------------------------


class Anchor:
    """天元锚：世界观的核心不变量。

    一个锚是一个可校验的命题，例如「凡角色必须有名」。
    锚是秩序的原点：所有规则都声明守护哪个锚。
    """

    def __init__(self, name: str, claim: str, check: str = "") -> None:
        if not name or not claim:
            raise ValueError("锚必须有名称与命题")
        self.name = name
        self.claim = claim
        # check 为可选的校验表达式说明（文档性），v0.1 不做表达式求值
        self.check = check

    def fingerprint(self) -> str:
        payload = json.dumps(
            {"name": self.name, "claim": self.claim}, ensure_ascii=False,
            sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    def __repr__(self) -> str:  # pragma: no cover
        return f"Anchor({self.name!r})"


# ---------------------------------------------------------------------------
# 序则：从锚出发的判定规则
# ---------------------------------------------------------------------------


class Rule:
    """序则：一条可执行的判定规则。

    predicate 接收陈述 dict，返回 (ok: bool, reason: str)。
    守护锚（anchor_name）声明本规则守护的天元锚。
    """

    def __init__(self, name: str, anchor_name: str, predicate) -> None:
        if not name:
            raise ValueError("规则必须有名称")
        if not callable(predicate):
            raise ValueError("规则必须有可调用判定")
        self.name = name
        self.anchor_name = anchor_name
        self._predicate = predicate

    def judge(self, statement: dict[str, Any]) -> tuple[bool, str]:
        try:
            ok, reason = self._predicate(statement)
        except Exception as exc:  # 规则内部错误＝违序，不静默
            return False, f"规则执行异常: {exc}"
        return bool(ok), str(reason)

    def __repr__(self) -> str:  # pragma: no cover
        return f"Rule({self.name!r} -> {self.anchor_name!r})"


# ---------------------------------------------------------------------------
# 秩序裁决：逐规则校验
# ---------------------------------------------------------------------------


class Order:
    """秩序：锚集＋规则集，对陈述做裁决。

    裁决语义：
    - 陈述必须命中至少一个锚的辖域（scope 键），否则「无锚可依」＝违序。
    - 命中锚下的全部规则都过＝合序；任一规则不过＝违序并给出原因。
    """

    def __init__(self) -> None:
        self.anchors: dict[str, Anchor] = {}
        self.rules: dict[str, list[Rule]] = {}  # anchor_name -> rules

    def set_anchor(self, anchor: Anchor) -> None:
        if anchor.name in self.anchors:
            raise ValueError(f"锚重复: {anchor.name}")
        self.anchors[anchor.name] = anchor
        self.rules.setdefault(anchor.name, [])

    def add_rule(self, rule: Rule) -> None:
        if rule.anchor_name not in self.anchors:
            raise ValueError(f"规则 {rule.name} 守护的锚不存在: {rule.anchor_name}")
        self.rules[rule.anchor_name].append(rule)

    def adjudicate(self, statement: dict[str, Any]) -> dict[str, Any]:
        """对陈述裁决：返回 verdict（合序/违序）、violations 与依据链。"""
        scope = statement.get("scope")
        if scope not in self.anchors:
            return {
                "verdict": "违序",
                "violations": [f"无锚可依: scope={scope!r}"],
                "checked": [],
            }
        violations: list[str] = []
        checked: list[str] = []
        for rule in self.rules[scope]:
            ok, reason = rule.judge(statement)
            checked.append(f"{rule.name}:{'过' if ok else '不过'}")
            if not ok:
                violations.append(f"{rule.name}: {reason}")
        verdict = "合序" if not violations else "违序"
        return {"verdict": verdict, "violations": violations, "checked": checked}


# ---------------------------------------------------------------------------
# 秩序册：裁决留痕（追加写＋链式哈希）
# ---------------------------------------------------------------------------


class Ledger:
    """秩序册：裁决留痕，链式哈希防篡改。

    每条记录 = {ts, statement, verdict, prev_hash, hash}。
    verify() 逐条重算哈希，任何篡改当场现形。
    """

    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    def record(self, statement: dict[str, Any], result: dict[str, Any]) -> str:
        prev_hash = self.entries[-1]["hash"] if self.entries else "GENESIS"
        payload = json.dumps(
            {"statement": statement, "verdict": result["verdict"],
             "violations": result["violations"], "prev_hash": prev_hash},
            ensure_ascii=False, sort_keys=True)
        h = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        self.entries.append({
            "ts": time.time(),
            "statement": statement,
            "verdict": result["verdict"],
            "violations": result["violations"],
            "prev_hash": prev_hash,
            "hash": h,
        })
        return h

    def verify(self) -> tuple[bool, int]:
        """覆盘：逐条重算链式哈希。返回 (是否完整, 条数)。"""
        prev = "GENESIS"
        for i, e in enumerate(self.entries):
            payload = json.dumps(
                {"statement": e["statement"], "verdict": e["verdict"],
                 "violations": e["violations"], "prev_hash": prev},
                ensure_ascii=False, sort_keys=True)
            expect = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            if e["prev_hash"] != prev or e["hash"] != expect:
                return False, i
            prev = e["hash"]
        return True, len(self.entries)

    def replay(self, upto: int | None = None) -> list[dict[str, Any]]:
        """回放：按时间序重放裁决（只读）。"""
        if upto is None:
            return list(self.entries)
        return self.entries[:upto]
