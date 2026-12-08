# AI 结对编程记录（AI_Prompts_Log）

## 记录说明

| 项目 | 内容 |
| --- | --- |
| 记录目的 | 展示 Vibe Coding 中“意图表达 → AI 生成 → 人工验证与修正”的完整过程 |
| 使用方式 | 对话式 AI 编程助手 + 本地 Python 运行 / unittest 反馈 |
| 记录数量 | 3 次代表性对话（前 2 次已整理，第 3 次整理中） |
| 整理日期 | 2026-12-09 |
| 对应模型 | 以成员实际使用的对话模型为准（项目不绑定特定模型） |

> 本文件是结项时对三次代表性结对编程对话的整理稿：保留提示词原文和 AI 输出中的关键代码块，并记录人工介入的位置与验证方法。文中的源码结果均可在 `converter.py`、`main.py`、`test_converter.py` 中对照。AI 输出只作为工程草稿，最终行为以测试通过版本为准。

---

## 对话 1：需求拆分与分层架构

### 1.1 提示词（Prompt）

**角色设定**：你是一名资深 Python GUI 开发者，同时熟悉计算机科学导论课程。

**任务**：为“进制转换步骤演示器”设计一个可维护的桌面程序。

**具体需求**：

1. 使用 Python 3.10+ 和 Tkinter，只允许标准库。
2. 支持二、八、十、十六进制之间的非负整数转换，最多 32 位，十六进制字母不区分大小写。
3. 不能只显示最终结果，要把每次位权展开或除基取余拆成步骤，支持下一步、上一步。
4. 非十进制之间互转时，先转为十进制，再转为目标进制。
5. 核心算法和界面分文件，核心算法能脱离窗口单独测试。
6. 代码需要详细中文注释，结构模块化，错误提示要能定位到字符位置。

**约束**：

- 不要使用浮点数表示位权。
- 不要支持小数、负数、科学计数法和 `0x` 前缀。
- 先给出需求拆分和模块接口，再给出骨架代码；不要使用第三方库。

### 1.2 AI 原始输出（核心内容）

> 以下是 AI 在本次回答中给出的需求拆分、接口设计和骨架代码的关键部分，保留当时的表述与结构。

```markdown
## 需求拆分

1. 输入层：原始字符串 → 校验进制、长度、字符 → 规范化大写。
2. 算法层：
   - 源进制为 10：直接得到整数值。
   - 源进制非 10：按位权展开并生成每项步骤。
   - 目标进制为 10：返回十进制结果。
   - 目标进制非 10：循环除以目标基数，记录余数，再倒序拼接。
3. 数据层：Step(phase, expression, explanation)；Conversion(source, source_base,
   target_base, result, steps)。
4. 表现层：Tkinter 窗口只负责输入、按钮状态、步骤展示和复制。

## 模块接口

converter.convert(raw: str, source_base: int, target_base: int) -> Conversion
main.ConverterApp(root: tk.Tk)

## 关键设计

- 步骤对象使用 dataclass，界面通过 index 控制只展示前 index + 1 步。
- 源进制与目标进制相同的情况需要单独处理，否则短除会得到不必要的过程。
- 所有中间数值保持 int 类型。
```

```python
from dataclasses import dataclass
from textwrap import wrap

DIGITS = "0123456789ABCDEF"
BASES = (2, 8, 10, 16)
MAX_DIGITS = 32

@dataclass(frozen=True)
class Step:
    phase: str
    expression: str
    explanation: str

@dataclass(frozen=True)
class Conversion:
    source: str
    source_base: int
    target_base: int
    result: str
    steps: tuple[Step, ...]

def convert(raw: str, source_base: int, target_base: int) -> Conversion:
    if source_base not in BASES or target_base not in BASES:
        raise ValueError("请选择二、八、十或十六进制。")

    original = raw.strip()
    if not original:
        raise ValueError("请输入一个非负整数。")
    if len(original) > MAX_DIGITS:
        raise ValueError(f"最多输入 {MAX_DIGITS} 位数字（包括前导零）。")

    valid = DIGITS[:source_base]
    for position, ch in enumerate(original, 1):
        if ch not in valid and ch not in valid.lower():
            raise ValueError(
                f"第 {position} 位字符 {ch!r} 不适用于 {source_base} 进制；允许：{valid}。"
            )
    # ... 后续由算法对话继续补全
```

### 1.3 人工介入与微调

| 介入点 | AI 草稿中的情况 | 人工修改 | 验证方式 |
| --- | --- | --- | --- |
| 范围约束 | 接口设计中预留了 `DIGITS` 到 `F` 的通用符号表 | 明确只允许 `BASES = (2, 8, 10, 16)`，非法进制直接报错 | `convert("10", 3, 10)` 断言抛出 `ValueError` |
| 前导零 | 只提到 `strip()` 去空白 | 补充“允许前导零但不保留”的规则；同进制时 `lstrip("0") or "0"` | `000f → F`、`000 → 0` |
| 十六进制校验 | 容易出现 `int(s, base)` 接受前缀的隐式行为 | 改为逐字符白名单校验，明确拒绝 `0x12` | 非法输入用例覆盖 `0x12` |
| 输入边界 | 未明确位数上限 | 设定 `MAX_DIGITS = 32`，并计入前导零 | 超 32 位用例 |
| 不可变数据 | 初稿计划使用普通列表 | `steps` 改为元组，`Conversion` / `Step` 设为 `frozen=True` | 步骤生成后只读，界面只取前缀 |
| 同进制处理 | 初稿只在 `source == target` 时返回原字符串 | 统一大写并去除多余前导零，同时生成“同进制”说明步骤 | `test_valid_normalization` |

**形成的文件**：`converter.py` 的数据模型与输入校验段；`Project_Requirements_and_Design.md` 第 2–6 章的需求与设计骨架。

---

## 对话 2：位权展开与除基取余的步骤生成

### 2.1 提示词（Prompt）

**角色设定**：你是一名擅长算法可视化的 Python 教师。

**任务**：在已有 `converter.py` 骨架上补全 `convert()`，让每一步都能在界面上展示。

**必须满足的行为**：

1. 非十进制输入从最高位到最低位生成位权展开步骤，最后生成“位权求和”。
2. 目标进制不是十进制的，生成每一轮 `remaining ÷ base = quotient 余 remainder`，并说明该余数对应从右数第几位。
3. 余数最后要倒序拼接；十六进制余数 10–15 要显示成 `A–F`，并在解释中标出十进制值。
4. 输入 `45`、源 10、目标 2 时，完整步骤必须包含：
   - `45 ÷ 2 = 22 余 1`
   - `22 ÷ 2 = 11 余 0`
   - `11 ÷ 2 = 5 余 1`
   - `5 ÷ 2 = 2 余 1`
   - `2 ÷ 2 = 1 余 0`
   - `1 ÷ 2 = 0 余 1`
   - “倒序读余数”步骤
5. 输入 `0` 时必须有结果 `"0"`，不能返回空串。
6. 不要用 `float`；不要修改已经约定的 `Conversion` 和 `Step` 字段。

**调试信息**：第一版草稿在 `convert("0", 10, 2)` 时返回空结果，且调试输出显示循环一次也没有进入。请一并说明原因和修复方式。

### 2.2 AI 原始输出（核心内容）

> AI 首先指出问题出在 `while remaining > 0:` 对 0 不执行，然后给出以下实现思路与代码。代码块保留关键实现；后续由人工补齐界面所需的格式化细节。

```python
def convert(raw: str, source_base: int, target_base: int) -> Conversion:
    # ... 校验代码沿用对话 1 的结果
    source = original.upper()

    if source_base == target_base:
        result = source.lstrip("0") or "0"
        steps = (Step("同进制", result,
                      "源进制与目标进制相同，无需换算，只统一字母大小写并去掉多余的前导零。"),)
        return Conversion(source, source_base, target_base, result, steps)

    steps: list[Step] = []
    if source_base == 10:
        value = int(source)
        steps.append(Step("确认十进制", f"十进制数值 = {value}",
                          "输入已经是十进制，可以直接用目标进制的基数做除法。"))
    else:
        value = 0
        for index, ch in enumerate(source):
            exponent = len(source) - 1 - index
            digit = DIGITS.index(ch)
            weight = source_base ** exponent
            term = digit * weight
            value += term
            symbol = ch if digit < 10 else f"{ch}（{digit}）"
            steps.append(Step(
                "位权展开",
                f"{symbol} × {source_base}^{exponent} = {term}",
                f"从左到右第 {index + 1} 位，右边有 {exponent} 位，所以指数是 {exponent}。"
            ))
        steps.append(Step("位权求和", f"十进制数值 = {value}", "所有数位已经累加完毕。"))

    if target_base == 10:
        return Conversion(source, source_base, target_base, str(value), tuple(steps))

    remaining = value
    remainders: list[str] = []
    while True:
        quotient, remainder = divmod(remaining, target_base)
        symbol = DIGITS[remainder]
        remainders.append(symbol)
        steps.append(Step(
            "除基取余",
            f"{remaining} ÷ {target_base} = {quotient} 余 {remainder}",
            f"第 {len(remainders)} 轮取出的余数对应从右数第 {len(remainders)} 位。"
        ))
        if quotient == 0:
            break
        remaining = quotient

    result = "".join(reversed(remainders))
    steps.append(Step("倒序读余数", "从最后一轮的余数读到第一轮",
                      "第一轮取出的是最低位，最后一轮取出的是最高位。倒序拼接得到：\n" + result))
    return Conversion(source, source_base, target_base, result, tuple(steps))
```

AI 对 0 输入的解释要点：

```text
原草稿使用 while remaining > 0，remaining 初始为 0，条件立即为假，
所以结果列表为空。改为至少执行一次的循环结构，并在商为 0 时结束，
可以生成 "0 ÷ 2 = 0 余 0"，最终倒序拼接得到 "0"。
```

### 2.3 人工介入与微调

1. **修复 0 的循环边界**：采纳 `while True` + 商为 0 时 `break`，并补充 `convert("0", 10, 2).result == "0"` 的测试。
2. **让每轮展示的被除数正确**：AI 草稿在解释文字中直接写 `value`，人工将其改为当轮的 `remaining`，避免从第二轮开始显示最初的总数而不是当前的商。
3. **补齐剩余符号说明**：算式 `... 余 13` 对十六进制演示不够直观，人工增加 `13（目标进制符号 D）` 的映射文案；十六进制输入位则保留 `D（13）`。
4. **明确停止提示**：在解释中区分“下一轮用本轮的商继续除”与“商为 0，停止除法”，便于课堂讲解。
5. **长结果换行**：在“倒序读余数”步骤中使用 `textwrap.wrap(result, width=48)`，避免 32 位十六进制转换后的 128 位二进制串在详情区挤成一行。
6. **人工核对样例**：逐条比对 `45` 的 6 轮除法，最终写成 `test_decimal_to_binary_shows_all_divisions_and_reverse` 和 `test_hex_remainder_uses_display_symbol`。

人工验证后的实际输出：

```text
45 ÷ 2 = 22 余 1
22 ÷ 2 = 11 余 0
11 ÷ 2 = 5 余 1
5 ÷ 2 = 2 余 1
2 ÷ 2 = 1 余 0
1 ÷ 2 = 0 余 1
倒序：1 0 1 1 0 1 → 101101
```

**形成的文件**：`converter.py` 中完整的 `convert()`；`test_converter.py` 的核心算法测试。
