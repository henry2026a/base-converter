# 进制转换步骤演示器

**用一步步计算，把二、八、十、十六进制之间的转换讲清楚。**

一个使用 Python + Tkinter 编写的桌面教学程序：输入非负整数，选择源进制与目标进制，程序会将位权展开或除基取余拆成可前进、可回退的计算记录，在最后一步才给出答案。

![测试通过](https://img.shields.io/badge/tests-10%20passed-067365)
![Python](https://img.shields.io/badge/Python-3.10%2B-12253A)
![依赖](https://img.shields.io/badge/dependencies-none-E7F5F1)
![License](https://img.shields.io/badge/license-MIT-D7E2EA)

![程序运行截图](docs/images/screenshot-complete.png)

## ✨ 功能特性

- **四种进制，十六种组合**：二、八、十、十六进制之间任意双向转换。
- **完整推导过程**：非十进制先做位权展开，再按目标进制除基取余，最后倒序读余数。
- **逐步演示与回看**：左侧累计已走步骤，右侧显示当前算式与中文解释；支持“下一步 / 上一步”。
- **结果后置，避免跳步**：未到末步时结果区为空、复制按钮禁用；到达末步才解锁结果。
- **输入校验精确到位置**：非法字符、超长、小数、正负号、进制前缀都会被拒绝，并指出出错位数。
- **无第三方依赖**：仅使用 Python 标准库，下载后即可离线运行。

## 🚀 快速开始

### 1. 环境要求

- Python **3.10 或更高版本**
- 包含 Tkinter（Windows 官方 Python 安装程序通常默认包含）

检查环境：

```powershell
python --version
python -c "import tkinter; print('Tkinter 可用')"
```

### 2. 获取代码

```powershell
git clone https://github.com/henry2026a/base-converter.git
cd base-converter
```

> 仓库地址：<https://github.com/henry2026a/base-converter>。

如果不使用 Git，也可以直接进入本项目目录运行。

### 3. 运行程序

在本目录打开终端：

```powershell
python main.py
```

若 `python` 不可用而已安装 Windows Python 启动器：

```powershell
py -3 main.py
```

程序无需安装依赖，也无需联网。

## 🖥️ 界面预览

| 演示进行中 | 转换完成 |
| --- | --- |
| ![演示到第 6 步](docs/images/screenshot-step.png) | ![十六进制转十进制完成](docs/images/screenshot-complete.png) |
| 结果未解锁，只显示已走步骤 | 左侧保留完整记录，右侧显示结果与复制按钮 |

界面分为三块：顶部输入区用于填写数值与进制，左侧“计算记录”保留历史，右侧“当前步骤”展示进度和解释；底部固定放置重置、上一步、下一步。

## 📖 使用指南

1. 输入数值，选择“源进制”和“目标进制”，点击 **开始演示**；也可以直接按 `Enter`。
2. 点击 **下一步** 逐条展开计算记录；点击 **上一步** 回看已经展示的步骤。
3. 到达最后一步后，右下角显示转换结果并解锁 **复制**。
4. 点击 **重置** 清空输入；修改数值或任意进制也会自动清除旧步骤和旧结果。
5. 点击“试一试”中的示例，可一键演示以下三条路径：
   - `45（十）→ 二`
   - `2D（十六）→ 十`
   - `101101（二）→ 八`

### 输入规则

| 项目 | 规则 |
| --- | --- |
| 数值范围 | 非负整数，最多 32 位（包含前导零） |
| 支持的进制 | 2、8、10、16 |
| 十六进制字母 | 大小写均可，输出统一为大写 |
| 前导零 | 允许输入，结果中不保留多余前导零 |
| 不支持 | 正负号、小数、科学计数法、`0x` / `0b` 前缀、全角数字、空格分隔 |
| 同进制转换 | 仅规范化为大写并去掉多余前导零，例如 `000f` → `F` |

示例：

```text
45（十） → 101101（二）
2D（十六） → 45（十）
101101（二） → 55（八）
```

## 🧪 测试

在项目根目录执行：

```powershell
python -m unittest -v
```

测试包含 **8 项核心算法测试 + 2 项界面交互测试**，覆盖：

- 16 种进制组合与边界值（0、1、15、16、255、65535、`2^32 - 1` 等）
- 十进制转二进制的逐轮除法算式与倒序步骤
- 十六进制位权展开及字母映射
- 同进制规范化、非法字符定位、超长输入
- 32 位 `F` 转二进制的 128 位精确结果
- 界面前进/后退/复制/重置以及输入变化后的状态清理

最近一次运行结果：

```text
Ran 10 tests in 0.456s
OK
```

> 界面测试需要可用的桌面会话；无图形会话时，测试会明确跳过，不会伪装为通过。

## 🏗️ 项目结构

```text
base-converter/
├─ main.py                               # Tkinter 界面与交互控制
├─ converter.py                          # 纯算法：校验、位权展开、除基取余、步骤生成
├─ test_converter.py                     # 核心算法与界面冒烟测试
├─ Project_Requirements_and_Design.md    # 需求、设计、验收与选题修订说明
├─ AI_Prompts_Log.md                     # 三次 AI 结对编程记录与人工修订
├─ README.md                             # 项目主页与运行指南
├─ LICENSE                               # MIT 开源许可证
├─ docs/
│  ├─ Git协作记录.md                     # 本地分支、冲突与提交记录
│  ├─ 课程作业提交清单.md                # PDF 要求逐项对照
│  └─ images/
│     ├─ architecture.png                # 系统架构图
│     ├─ screenshot-step.png             # 演示中截图
│     └─ screenshot-complete.png         # 完成态截图
└─ .github/PULL_REQUEST_TEMPLATE.md       # Pull Request 审查模板
```

核心设计：`converter.py` 不导入 Tk，`convert()` 一次返回不可变的 `Conversion`；`main.py` 只保存当前步骤索引和界面状态。架构图与设计论证见 [Project_Requirements_and_Design.md](Project_Requirements_and_Design.md)。

## 📚 项目文档

- [需求与设计文档](Project_Requirements_and_Design.md)：背景、功能需求、架构、算法、测试矩阵、选题迭代。
- [AI 结对编程记录](AI_Prompts_Log.md)：3 次代表性提示词、AI 输出要点、人工修复与幻觉排查。
- [Git 协作记录](docs/Git协作记录.md)：分支、合并、真实冲突解决过程与提交记录。
- [课程作业提交清单](docs/课程作业提交清单.md)：对照 PDF 逐项检查交付物。

## 👥 贡献者名单与团队分工

> 下表为 3 人小组的最终角色分工；各成员的提交、分支与合并记录可在本地 Git 历史中核对。

| 成员 | 学号 | 主要贡献 | 对应分支 / 记录 |
| --- | --- | --- | --- |
| 于智远（组长） | 2610570005 | 需求拆分、架构设计、代码审查、合并发布 | `main`、`docs/readme-release`、`docs/submission-record` |
| 陈莹莹 | 2610570024 | 进制转换核心算法、步骤数据模型、单元测试与边界用例、AI 结对记录整理 | `feature/core-converter`、`feature/gui-demo`（测试）、`feature/ai-prompts-log` |
| 熊佳怡 | 2610570020 | Tkinter 界面、交互状态与结果复制、需求文档与选题审核修订 | `feature/gui-demo`、`feature/requirements-and-design` |

### 贡献说明

- **项目组共同完成**：需求讨论、AI 输出审核、本地运行验证与最终演示准备。
- **核心算法**：以整数位权和 `divmod` 生成步骤，不使用浮点近似。
- **界面交互**：以“未到末步不显示结果”为核心约束，输入变化即清空过期状态。
- **测试验收**：所有改动合并前运行 `python -m unittest -v`，以 10 项测试全部通过为集成门槛。

## 🌿 Git 协作

- `main`：受保护的集成分支，只保留经过验证的提交。
- 功能分支：`feature/core-converter`、`feature/gui-demo`、`feature/requirements-and-design`、`feature/ai-prompts-log`。
- 文档分支：`docs/readme-release`、`docs/submission-record`。
- 提交规范：`feat:` / `test:` / `docs:` / `fix:` / `chore:`。
- 合并策略：保留分支合并提交；`README.md` 的一次真实冲突已经人工协商解决。

各功能分支均经 Pull Request 审查后以 `--no-ff` 合并到 `main`，合并提交保留完整分支历史；提交号与 PR 记录见 [Git 协作记录](docs/Git协作记录.md)。

## 🤖 AI 结对编程

本项目在需求拆分、核心算法和界面调试中使用 AI 结对编程。团队保留了三次有代表性的提示词、AI 原始输出、发现的偏差与人工修订，完整内容见 [AI_Prompts_Log.md](AI_Prompts_Log.md)。

## 📄 开源协议

本项目采用 **MIT License** 开源，允许学习、修改、分发和再发布；请保留版权与许可声明。完整文本见 [LICENSE](LICENSE)。

---

**把进位制的“会算”，变成“看得见为什么这样算”。**
