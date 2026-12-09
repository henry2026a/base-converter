# AI 结对编程记录（AI_Prompts_Log）

## 记录说明

| 项目 | 内容 |
| --- | --- |
| 记录目的 | 展示 Vibe Coding 中“意图表达 → AI 生成 → 人工验证与修正”的完整过程 |
| 使用方式 | 对话式 AI 编程助手 + 本地 Python 运行 / unittest 反馈 |
| 记录数量 | 3 次代表性对话 |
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

---

## 对话 3：Tkinter 界面与 Vibe Debug

### 3.1 提示词（Prompt）

**角色设定**：你是一名资深 Tkinter GUI 开发者。

**任务**：在已有 `ConverterApp` 类上完善交互，不要改动 `convert()` 的函数签名和返回类型。

**界面要求**：

1. 窗口初始约 `1060×748`，小屏幕时按可用屏幕尺寸收缩，最小 `750×600`。
2. 顶部放输入框、源进制/目标进制下拉框、开始按钮和三个示例按钮。
3. 主体左侧是计算记录表格，右侧是当前步骤详情和结果区。
4. 底部固定放重置、上一步、下一步，提示文字可以自动换行。
5. 点击“下一步”后才展开下一条记录；未到末步不显示结果、复制按钮禁用。
6. 到末步后显示结果并允许复制；点“上一步”要重新隐藏结果，防止抄答案。
7. 修改输入框或任一下拉框时，自动清空旧转换，避免步骤与当前输入不一致。
8. 长算式要有水平滚动，详情文字与结果区不能被长内容挤出窗口。

**追加调试信息**：

- 早先草稿在演示第一步时就显示了结果，界面测试 `test_next_previous_copy_and_reset` 在“第一步结果应为空”处失败。
- 把数值从 `2D` 改成 `2E` 后，旧步骤仍然留着，点击复制会复制旧结果。
- 输入 32 位十六进制并转二进制时，算式列宽超过窗口，需要横向滚动。

请给出状态管理方案、关键回调代码和排查顺序；保留现有对象的命名习惯。

### 3.2 AI 原始输出（核心内容）

> AI 给出的关键状态管理与渲染代码（节选；省略纯布局代码）：

```python
class ConverterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.conversion: Conversion | None = None
        self.index = 0
        self.raw = tk.StringVar()
        self.source = tk.StringVar(value=BASE_LABELS[10])
        self.target = tk.StringVar(value=BASE_LABELS[2])
        self.result = tk.StringVar()
        # 任何输入发生变化都清空旧转换
        for variable in (self.raw, self.source, self.target):
            variable.trace_add("write", self._on_input_changed)
        root.bind("<Return>", lambda _: self.start())

    def _clear(self) -> None:
        self.conversion = None
        self.index = 0
        self.tree.delete(*self.tree.get_children())
        self.tree.xview_moveto(0)
        self._set_detail("等待输入", "输入数值、选择源进制和目标进制，然后点击「开始演示」。")
        self._show_result()
        self.prev_button.configure(state="disabled")
        self.next_button.configure(state="disabled")

    def _on_input_changed(self, *_args) -> None:
        if self.conversion is not None:
            self._clear()

    def _render(self) -> None:
        conversion = self.conversion
        if conversion is None:
            return
        total = len(conversion.steps)
        current = conversion.steps[self.index]
        completed = self.index == total - 1
        self.progress.set(f"{self.index + 1} / {total}")
        self._set_detail(current.expression, current.explanation)
        self.tree.delete(*self.tree.get_children())
        for i, step in enumerate(conversion.steps[: self.index + 1]):
            self.tree.insert("", "end", values=(f"{i + 1:02}", step.phase, step.expression),
                             tags=("active",) if i == self.index else ())
        self.prev_button.configure(state="normal" if self.index else "disabled")
        self.next_button.configure(state="disabled" if completed else "normal")
        if completed:
            self._show_result(conversion.result, conversion.target_base)
        else:
            self._show_result()

    def copy_result(self) -> None:
        if self.result.get():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.result.get())
```

AI 给出的调试顺序：

1. 先核对状态源：`conversion` 是否为空、`index` 是否指向末步。
2. 再核对按钮启用条件是否与 `completed` 绑定。
3. 检查 `trace_add` 是否会在 `load_example()` 设置变量时误触发多次清空。
4. 最后检查长文本布局，优先用滚动而不是缩小字体。

### 3.3 人工介入与 Vibe Debug

| 现象 | 根因 | 人工修复 | 验证 |
| --- | --- | --- | --- |
| 第一步就出现结果 | 初稿在 `_render()` 中无条件显示 `conversion.result` | 用 `completed = self.index == total - 1` 门控 `_show_result()`；中途传入空值并禁用复制按钮 | 界面测试：第 1 步 `result.get() == ""`；末步为 `101101` |
| 修改输入或进制后旧结果残留 | 变量变化只更新文本，未清空 `conversion` 与表格 | 用 `trace_add("write", self._on_input_changed)` 触发 `_clear()`；错误状态下也允许清理 | 切换源进制后 `conversion is None`、树为空 |
| 点击“复制”可能复制旧值 | 仅靠 `result` 非空判断不够，按钮在未完成时仍可点 | 统一由 `_show_result()` 同步 `Entry` 与按钮 `state`，首步后禁用、末步后启用 | `copy_button.invoke()` 后剪贴板为 `101101` |
| 输入错误时窗口残留旧步骤 | 校验异常分支没有清空视图 | `start()` 开头先 `_clear()`，捕获 `ValueError` 后只设置错误提示 | 输入 `102` 后表格为空、下一步禁用 |
| 长算式被截断 | 固定列宽、详情区没有滚动 | 表格加横向滚动条；按字体测量动态调整算式列宽；详情 Text 加纵向滚动 | 32 个 `F` 的表达式可完整滚动查看 |
| 小屏按钮被遮住 | 初始尺寸固定 | 根据 `winfo_screenwidth/height` 收缩初始窗口，`minsize(750,600)`，底部按钮区先打包固定 | 1060×748 与 750×600 手工检查 |

另外两项人工细化：

- **关闭表格行选择**：`selectmode="none"`、`takefocus=False`，防止用户误以为可以点击表格行修改步骤。
- **表格高亮**：当前步骤使用 `TEAL_LIGHT` 标签，而不仅是文本说明，投屏时更容易定位。

人工复跑结果：

```text
test_next_previous_copy_and_reset ... ok
test_invalid_input_and_base_change_clear_stale_steps ... ok
Ran 10 tests in 0.456s
OK
```

**形成的文件**：`main.py` 的状态变量、`_clear()`、`_render()`、`copy_result()` 以及布局滚动配置；`test_converter.py` 的界面测试。

---

## 三次对话总结

| # | 目标 | AI 的主要贡献 | 人工不能省略的工作 |
| --- | --- | --- | --- |
| 1 | 需求与架构 | 模块拆分、数据类、校验骨架 | 收敛范围、明确边界与错误规范、决定可测试性约束 |
| 2 | 算法实现 | 位权与短除框架、循环结构建议 | 发现 0 输入缺陷、核对每轮变量、补足解释与长结果换行 |
| 3 | 界面与调试 | 状态绑定、渲染与复制回调骨架 | 以测试反推门控条件、修复旧状态、处理真实窗口约束 |

### 已识别并修正的 AI 常见偏差

| 偏差 | 为什么不可直接采用 | 本项目处理 |
| --- | --- | --- |
| “支持任意 2–36 进制” | 超出课程要求，增加符号表与错误面 | 固定为 2/8/10/16 |
| 用浮点权值计算 | 长整数会产生精度问题 | 只使用整数幂与 `divmod` |
| `while remaining > 0` 处理短除 | 输入 0 时没有步骤 | 改为至少执行一次的循环 |
| 未完成时也显示结果 | 违背“步骤演示”的核心目标 | 以 `completed` 门控结果与复制按钮 |
| 允许负数/小数/前缀 | 输入规则和显示逻辑都需要额外设计 | 明确拒绝并给出错误位置 |
| 认为 `int(s, base)` 可替代逐字符校验 | 会接受 `0x`、空白等非预期格式 | 自己实现白名单校验 |
| 固定窗口尺寸 | 小屏可能看不到控制按钮 | 按屏幕尺寸收缩并设置最小尺寸 |

### 复核命令

```powershell
python -m unittest -v
```

最终以 **10 项测试全部通过** 作为 AI 输出被采纳的前提；任何 AI 生成的改动都不能绕过测试直接进入 `main`。
