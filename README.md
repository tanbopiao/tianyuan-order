# 天元秩序（Tianyuan Order）

> **命名即种子（Naming as Seed）**：本仓从道统命名生长而来——名字承载「命名 → 逻辑本体 → 架构 → 算子」的映射，架构从名字里长出来。
> 理念全文：《[命名即种子：从道统长出的软件生长范式](https://www.huodouai.com/whitepaper/naming-as-seed-article-20261128.html)》 · 仓库全景：[开源窗户](https://www.huodouai.com/whitepaper/opensource-window-20261128.html)


> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
**世界观规则体系 · 中心基准与可校验的秩序** · v0.1

把一个虚构世界观的「自洽」变成可判定的东西：一个公认的中心基准（天元锚），一组从基准出发的规则（序则），对任何陈述给出**合序/违序**的裁决，裁决留痕可覆盘、篡改可发现。

纯标准库，Python >= 3.10，零依赖。

## 命名即架构

| 命名 | 逻辑本体 | 代码对应 |
|---|---|---|
| 天元 | 棋盘正中之星，原点与中心基准 | `Anchor`：核心不变量，唯一且可校验（指纹） |
| 序 | 规则与次序，从基准出发可判定 | `Rule`：声明守护哪个锚的判定函数 |
| 秩序裁决 | 对陈述给出合序/违序与依据 | `Order.adjudicate()`：逐规则校验，违序给原因 |
| 秩序册 | 裁决留痕，序本身可审计 | `Ledger`：追加写＋链式哈希，`verify()` 覆盘现形 |

架构从名字自然推出：**天元**是原点，**秩序**是以原点为参照的可校验次序——锚定、成序、裁决、留痕，四步闭环。

## 快速开始

```python
from tianyuan_order import Anchor, Ledger, Order, Rule

order = Order()
order.set_anchor(Anchor("命名锚", "凡登场角色必须有非空名称"))
order.add_rule(Rule(
    "名称非空", "命名锚",
    lambda s: (bool(str(s.get("name", "")).strip()), "名称为空")))

result = order.adjudicate({"scope": "命名锚", "name": "青圭"})
print(result["verdict"])   # 合序
print(result["violations"])  # []

ledger = Ledger()
ledger.record({"scope": "命名锚", "name": "青圭"}, result)
ok, n = ledger.verify()    # 覆盘：True, 1
```

## 运行测试

```bash
python3 test_tianyuan.py
```

覆盖：锚构造校验、规则挂锚约束、合序/违序/无锚判定、规则异常不静默、
秩序册覆盘、篡改现形、回放截断，以及示例世界观三连问回归。当前 13/13 全绿。

## 设计立场

- **义先于符**：锚是命题不是字符串匹配；规则是判定不是关键词表。
- **违序不静默**：规则内部异常按违序处理并留痕，不吞错。
- **序可审计**：裁决必须留痕，留痕必须可覆盘——没有覆盘的秩序只是口号。

## 许可证

Apache-2.0 — 见 [LICENSE](LICENSE)。

---

**Tianyuan Order** — a worldview rule system: one central anchor, checkable rules,
verdicts (合序/违序) for any statement, and a tamper-evident ledger. Stdlib only.

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is tianyuan-order?**
天元秩序（Tianyuan Order） (tianyuan-order) — 把一个虚构世界观的「自洽」变成可判定的东西：一个公认的中心基准（天元锚），一组从基准出发的规则（序则），对任何陈述给出合序/违序的裁决，裁决留痕可覆盘、篡改可发现。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
