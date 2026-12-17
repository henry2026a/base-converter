# Git 协作记录

> 本文件依据本仓库实际的 `git log`、分支、Pull Request 和合并输出整理；提交号与分支末端均可在本地复核。日期以本机提交时间为准。

## 1. 协作基线

- 项目根目录：`base-converter/`
- 默认分支：`main`
- 远端仓库：<https://github.com/henry2026a/base-converter>（GitHub，仓库所有者为组长账号 `henry2026a`）
- 分支策略：每个主题使用独立 `feature/*` 或 `docs/*` 分支，评审后以 `--no-ff` 合并，保留独立分支历史。
- 提交规范：`chore:` / `docs:` / `feat:` / `fix:` / `test:`；一次提交只做一件事。
- 工作区检查：提交时无 `__pycache__` 入库，`.gitignore` 已覆盖运行产物。

### 成员与 Git 身份

| 成员 | 学号 | 角色 | Git 身份 |
| --- | --- | --- | --- |
| 于智远（组长） | 2610570005 | 架构、代码审查、合并发布 | `于智远 <lifengyuan2021@163.com>` |
| 陈莹莹 | 2610570024 | 核心算法、测试、AI 记录 | `陈莹莹 <chenyingying2026@users.noreply.github.com>` |
| 熊佳怡 | 2610570020 | Tkinter 界面、需求文档 | `熊佳怡 <xiongjiayi2026@users.noreply.github.com>` |

## 2. 分支清单

| 分支 | 末端提交 | 用途 |
| --- | --- | --- |
| `main` | `f464ca2`（PR #5 合并后） | 集成全部已验证改动与 `v1.0.0` 标签 |
| `feature/requirements-and-design` | `068a19e` | 需求文档、架构图与选题审核修订 |
| `feature/core-converter` | `fdf25d0` | 数据模型、位权展开、除基取余步骤 |
| `feature/gui-demo` | `38c5837` | Tkinter 界面、交互逻辑、测试与缺陷修复 |
| `feature/ai-prompts-log` | `a608d4c` | AI 结对记录 |
| `docs/readme-release` | `524c341` | 发布版 README、截图、许可证与 PR 模板（含冲突解决合并） |
| `docs/submission-record` | 本记录所在提交（`git log -1 docs/submission-record`） | Git 协作记录与提交清单 |

## 3. 实际提交图

```text
*   f464ca2 (main) Merge pull request #5 from docs/readme-release
|\  
| *   524c341 (docs/readme-release) Merge branch 'main' into docs/readme-release
| |\  
| |/  
|/|   
* |   2cd3fa4 Merge pull request #4 from feature/ai-prompts-log
|\ \  
| * | a608d4c (feature/ai-prompts-log) docs: complete AI log with GUI debugging notes
| * | e409c5c docs: add AI pair-programming log for design and algorithm
|/ /  
| * b27118a (temp-conflict) chore: add MIT license and pull request template
| * ed3c1bd docs: revise README with usage guide, screenshots and contributor roles
|/  
*   cb77b6b Merge pull request #3 from feature/gui-demo
|\  
| * 38c5837 (feature/gui-demo) fix: prevent premature result display and add interface tests
| * 6180f44 test: add conversion unit tests and boundary cases
| * d214b19 fix: support small screens and long conversion expressions
| * 7132db1 feat: add step-by-step playback and result state handling
| * 34bb7b2 feat: add Tkinter desktop layout and theme
|/  
*   22f6334 Merge pull request #2 from feature/core-converter
|\  
| * fdf25d0 (feature/core-converter) feat: generate step-by-step conversion records
| * e8cea24 feat: generate place-value expansion steps
| * 1b9b3e6 feat: add conversion data model and input validation
|/  
*   9001d8f Merge pull request #1 from feature/requirements-and-design
|\  
| * 068a19e (feature/requirements-and-design) docs: revise requirements after topic review
| * cecbe1f docs: draft requirements and scope for base converter
|/  
* 2cd48f0 chore: initialize project repository
```

上述提交图止于 PR #5 合并后的 `main`（`f464ca2`）；随后由 PR #6 合并 `docs/submission-record`（即本记录）并创建 `v1.0.0` 标签，可用 `git log --all --graph --oneline --decorate` 查看最终指向。

### 提交明细

| 提交 | 说明 |
| --- | --- |
| `2cd48f0` | chore: initialize project repository |
| `cecbe1f` | docs: draft requirements and scope for base converter |
| `068a19e` | docs: revise requirements after topic review |
| `1b9b3e6` | feat: add conversion data model and input validation |
| `e8cea24` | feat: generate place-value expansion steps |
| `fdf25d0` | feat: generate step-by-step conversion records |
| `34bb7b2` | feat: add Tkinter desktop layout and theme |
| `7132db1` | feat: add step-by-step playback and result state handling |
| `d214b19` | fix: support small screens and long conversion expressions |
| `6180f44` | test: add conversion unit tests and boundary cases |
| `38c5837` | fix: prevent premature result display and add interface tests |
| `e409c5c` | docs: add AI pair-programming log for design and algorithm |
| `a608d4c` | docs: complete AI log with GUI debugging notes |
| `ed3c1bd` | docs: revise README with usage guide, screenshots and contributor roles |
| `b27118a` | chore: add MIT license and pull request template |
| `524c341` | Merge branch 'main' into docs/readme-release |
| `9001d8f` | Merge pull request #1 from feature/requirements-and-design |
| `22f6334` | Merge pull request #2 from feature/core-converter |
| `cb77b6b` | Merge pull request #3 from feature/gui-demo |
| `2cd3fa4` | Merge pull request #4 from feature/ai-prompts-log |
| `f464ca2` | Merge pull request #5 from docs/readme-release |

## 4. 真实合并冲突与解决

`feature/ai-prompts-log` 合并后，AI 结对章节已进入 `main` 的 `README.md`；`docs/readme-release` 分支把 README 升级为发布版，同样改写了尾部。PR #5 创建后，GitHub 提示该分支与 `main` 存在冲突。

在 `docs/readme-release` 分支上合并 `main`（本地等价于 `git pull origin main`）：

```text
$ git checkout docs/readme-release
$ git merge main
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

冲突文件为 `README.md`，冲突内容节选（为便于阅读只保留关键行）：

```text
<<<<<<< HEAD
...（前略）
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
=======
- 每个主题在独立的 `feature/*` 或 `docs/*` 分支上开发
- 合并前运行测试并互相审查
- 提交信息使用 `feat:` / `fix:` / `docs:` / `test:` / `chore:` 前缀
## AI 结对编程记录
本项目在需求拆分、核心算法和界面调试中使用 AI 结对编程。团队保留了三次有代表性的提示词、AI 原始输出、人工偏差修正与验证过程，完整内容见 [AI_Prompts_Log.md](AI_Prompts_Log.md)。
...（后略）
>>>>>>> 2cd3fa453ebb6b5a3c66df9a54212ffca2c9e207
```

### 人工协商与修复

1. **保留发布版结构**：采用 `docs/readme-release` 的完整 README，保留运行步骤、截图、团队分工、Git 说明和 MIT 许可。
2. **确认 AI 记录入口未丢失**：发布版 README 的 `## 🤖 AI 结对编程` 章节已链接 `AI_Prompts_Log.md`，解决冲突后再次核对。
3. **推送分支并完成 PR**：把解决后的合并提交推送到 `docs/readme-release`，PR #5 重新变为可合并，随后合并到 `main`。
4. **重新验证**：冲突解决后运行 `python -m unittest -v`，10 项全部通过。

解决冲突的合并提交位于 `docs/readme-release` 分支：`524c3413bfa8250985bf43e9d2a8543b6c1a6c63`（提交信息为 `Merge branch 'main' into docs/readme-release`）。

PR #5 的 GitHub 合并提交：`f464ca24290cd70b9429f27967a3efde79b303e2`。

最终测试摘要：

```text
test_all_base_pairs_and_boundaries (test_converter.ConversionTests) ... ok
test_decimal_to_binary_shows_all_divisions_and_reverse (test_converter.ConversionTests) ... ok
test_full_length_hex_to_binary_exact (test_converter.ConversionTests) ... ok
test_hex_remainder_uses_display_symbol (test_converter.ConversionTests) ... ok
test_hex_to_decimal_shows_the_two_place_values (test_converter.ConversionTests) ... ok
test_invalid_input (test_converter.ConversionTests) ... ok
test_other_base_pair_shows_both_phases (test_converter.ConversionTests) ... ok
test_valid_normalization (test_converter.ConversionTests) ... ok
test_invalid_input_and_base_change_clear_stale_steps (test_converter.InterfaceTests) ... ok
test_next_previous_copy_and_reset (test_converter.InterfaceTests) ... ok
----------------------------------------------------------------------
Ran 10 tests in 0.457s
OK
```

## 5. 合并请求（PR）记录

以下 PR 均在 GitHub 仓库创建，经代码审查后合并；Pull requests 页面可查看每条 PR 的讨论与合并时间线。

| PR | 来源分支 | 内容 | 合并提交 |
| --- | --- | --- | --- |
| #1 | `feature/requirements-and-design` | 需求、架构与选题审核修订 | `9001d8f` |
| #2 | `feature/core-converter` | 位权展开、除基取余与步骤数据模型 | `22f6334` |
| #3 | `feature/gui-demo` | Tkinter 界面、逐步演示与交互测试 | `cb77b6b` |
| #4 | `feature/ai-prompts-log` | 三次 AI 结对记录与人工修订说明 | `2cd3fa4` |
| #5 | `docs/readme-release` | README 发布版、许可证与 PR 模板（冲突已在分支上解决） | `f464ca2` |
| #6 | `docs/submission-record` | Git 协作记录与课程作业提交清单 | 由 PR #6 合并生成 |

## 6. 复核命令

```powershell
git status
git branch -a
git remote -v
git log --all --graph --oneline --decorate
git log --all --format="%h %ad %an %s" --date=iso
python -m unittest -v
```
