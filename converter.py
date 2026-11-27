"""生成可逐步播放的进制转换记录，不依赖界面库。"""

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
    """校验输入，并生成由位权展开、除基取余组成的教学步骤。"""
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
    source = original.upper()
    if source_base == target_base:
        result = source.lstrip("0") or "0"
        steps = (Step("同进制", result, "源进制与目标进制相同，无需换算，只统一字母大小写并去掉多余的前导零。"),)
        return Conversion(source, source_base, target_base, result, steps)

    steps: list[Step] = []
    if source_base == 10:
        value = int(source)
        steps.append(Step("确认十进制", f"十进制数值 = {value}", "输入已经是十进制，可以直接用目标进制的基数做除法。"))
    else:
        value = 0
        for index, ch in enumerate(source):
            exponent = len(source) - 1 - index
            digit = DIGITS.index(ch)
            weight = source_base ** exponent
            term = digit * weight
            previous = value
            value += term
            symbol = ch if digit < 10 else f"{ch}（{digit}）"
            steps.append(Step(
                "位权展开",
                f"{symbol} × {source_base}^{exponent} = {term}",
                f"从左到右第 {index + 1} 位，右边有 {exponent} 位，所以指数是 {exponent}。"
                f"\n把本项加到累计值：{previous} + {term} = {value}。",
            ))
        steps.append(Step("位权求和", f"十进制数值 = {value}", "所有数位对应的位权项已经累加完毕，得到十进制数。"))

    if target_base == 10:
        return Conversion(source, source_base, target_base, str(value), tuple(steps))

    # 第一轮余数对应最低位；商变为 0 时，所有数位均已取出。
    remaining = value
    remainders: list[str] = []
    while True:
        quotient, remainder = divmod(remaining, target_base)
        symbol = DIGITS[remainder]
        remainders.append(symbol)
        hint = "商为 0，停止除法。" if quotient == 0 else "下一轮用本轮的商继续除。"
        mapping = f"（目标进制符号 {symbol}）" if remainder >= 10 else ""
        steps.append(Step(
            "除基取余",
            f"{remaining} ÷ {target_base} = {quotient} 余 {remainder}{mapping}",
            f"第 {len(remainders)} 轮取出的余数 {symbol} 对应从右数第 {len(remainders)} 位。{hint}",
        ))
        if quotient == 0:
            break
        remaining = quotient

    result = "".join(reversed(remainders))
    # 长结果按固定宽度在详情中换行，保留可读的从高位到低位顺序。
    result_lines = "\n".join(wrap(result, width=48))
    steps.append(Step(
        "倒序读余数",
        "从最后一轮的余数读到第一轮",
        "第一轮取出的是最低位，最后一轮取出的是最高位。倒序拼接得到：\n" + result_lines,
    ))
    return Conversion(source, source_base, target_base, result, tuple(steps))
