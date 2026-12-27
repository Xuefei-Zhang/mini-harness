# mini-harness 中文 Wiki

这个项目用 30 天逐层手写一个编码智能体评测系统。当前可以运行的是[环境安装脚本](../scripts/setup.sh)和[离线回归测试](../scripts/tests/test_setup.py)。实验、沙箱、工具服务和评测器按学习计划逐步实现。

**第一次进仓库**，先按下方步骤验证环境，再看 [Day 1 任务书](daily/day01.md)。**继续学习**，先查[计划 §10 的进度表](plan/PLAN.md#10-进度追踪)，再按天选择任务。计划允许调整顺序，完成状态由学习者确认。

## 从仓库根目录开始

准备 Bash、Git、uv 和可用的 `python3`。项目选用 Python 3.12。首次安装可能需要下载解释器、依赖和构建工具。

```bash
./scripts/setup.sh
source .venv/bin/activate
python --version
pytest -q scripts/tests
ruff check .
```

- 看到 `imports OK` 且版本为 `Python 3.12.x`，说明主要依赖可以导入。安装和这些测试都不会启动服务或向模型发送请求。
- 脚本只在缺少 `.env` 时从 [配置示例](../.env.example) 创建它。使用本地 vLLM 无需云端密钥。选择云端服务时再编辑本地 `.env`，不要提交或粘贴其内容。
- 可再次执行 `./scripts/setup.sh`。它在仓库的 `.venv` 中按 [uv.lock](../uv.lock) 同步 [运行和开发依赖](../pyproject.toml)，保留额外安装的包。项目要求的包可能会调整到锁定版本。

[测试](../scripts/tests/test_setup.py)在临时目录中用真实 uv 和 Python 3.12 验证重复安装、配置保留、异常路径、锁文件不一致以及导入失败。测试使用合成配置和替代模块，禁止下载。要检查真实依赖，运行上面的安装脚本。激活环境后可用 `pytest -q` 运行仓库全部测试。

## 遇到错误时

| 现象 | 下一步 |
|---|---|
| `missing: ...` | 在当前终端用 `command -v uv git python3` 确认命令路径。 |
| 报错指向 `.env` 或 `.venv` | 用 `ls -ld .env .venv` 检查路径类型。脚本要求本地 Python 3.12 虚拟环境，遇到异常目录、损坏环境或指向外部的环境链接会退出。先核对归属并备份，避免直接清空。 |
| uv 提示锁文件需要更新 | 用 `git diff -- pyproject.toml uv.lock` 核对两者，确认版本和索引配置。脚本使用 `--locked`，会保留现有锁文件。 |
| 离线时找不到包或构建工具 | 离线安装依赖本机缓存。检查是否已缓存 Python 3.12 和构建依赖（含 Hatchling）。当前锁文件使用清华镜像，核对 uv 的索引与缓存来源。 |
| 找不到 Day 1 脚本 | 实验文件由学习者手写。先完成下面的源码阅读与问答。 |

## Day 1 从哪里入手

1. 打开 [pi-mono 学习地图](notes/pi-mono-learning-map.md)，在自己的 pi-mono 源码中精读 `packages/agent/src/agent-loop.ts`，浏览同目录下的 `agent.ts`。
2. 用自己的话回答[面试题](interview_prep.md) Q1、Q3、Q6。对照 [ReAct 中文摘要](notes/paper_summaries.md)和任务书里的必读文章，记录仍说不清的地方。
3. 按[任务书](daily/day01.md)手写 `experiments/day01_react_from_scratch.py`。自行决定何时连接本地 vLLM，用 `--provider vllm` 完成五个任务，把结果和复盘写在 `docs/notes/day01_review.md`。
4. [已有问题草稿](notes/day1.md)可供复习。按计划另写不超过 30 行的 `docs/notes/dayNN.md` 日志，记录成果、问题、明日三件事和代码行数、提交数。

助手可以准备环境、解释原理和审查你的代码。实验由你完成，助手不会代写、擅自调用模型或替你勾选进度。协作前可查[仓库约定](../AGENTS.md)和[学习约定](../CLAUDE.md)。

## 后续学习入口

| 阶段 | 学习主题与任务书 |
|---|---|
| 第 1 周 | [ReAct](daily/day01.md)、[异步 Python](daily/day02.md)、[提示词](daily/day03.md)、推理与[源码复盘](daily/day07.md) |
| 第 2 周 | [沙箱设计](daily/day08.md)、[集成测试](daily/day12.md)、[MCP 工具服务](daily/day13.md)、[智能体循环](daily/day14.md) |
| 第 3 周 | [技能](daily/day15.md)、[记忆](daily/day16.md)、[上下文管理](daily/day17.md)、[失败分析](daily/day18.md)、多智能体和 [KV 缓存](daily/day21.md) |
| 第 4 周 | [SWE-bench](daily/day22.md)、[长任务验证](daily/day26.md)、[指标与轨迹（计划 §7）](plan/PLAN.md)、[博客写作](daily/day27.md)、[模拟面试](daily/day29.md)与[投递](daily/day30.md) |

[全部任务书](daily/) · [前置知识和工具链](learning_map.md) · [扩展阅读](notes/recommended_reading.md) · [笔记目录](notes/) · [项目概览](../README.md)
