# MeshForge 开发记录

## 概述

本次会话对原始 MeshAgent 的 Python OOP 重构版本（MeshForge）进行了系统性改进，涉及日志系统、提示词工程、代码健壮性、实验管理四个方面。

---

## 一、日志系统重构

### 结构化日志层级

```
logs/{experiment}/
├── summary.jsonl
├── Q1/
│   └── r1/
│       ├── 001/              # 每次 LLM 交互独立子文件夹
│       │   ├── meta.json     # {type, timestamp, error_type}
│       │   ├── prompt.md     # 可读 LLM 提示词
│       │   ├── response.md   # LLM 返回
│       │   └── code.py       # 生成的 Python 代码
│       ├── 002/              # 执行报错
│       │   ├── meta.json
│       │   ├── code.py
│       │   └── error.txt
│       └── ...
├── Q2/
└── ...
```

### 关键特性

- **代码可读**：prompt/response/code 存为独立 `.md`/`.py` 文件，不再 JSON 转义
- **线程安全**：每个 query 创建独立 `QueryLogger` 实例，共享 `summary.jsonl` 使用锁保护
- **完整 traceback**：`error.txt` 存完整调用链，不再只有一行摘要

---

## 二、提示词工程

### 提示词模块化

`config/prompts/` 下每个 prompt 独立为 `.md` 文件：

```
config/prompts/
├── generate.md       # 非 CoT 直接生成
├── cot_summary.md    # CoT 步骤分解
├── cot_code.md       # CoT 单步代码生成
└── self_debug.md     # 自修复
```

### 模板引擎改进

从 `str.format()` 改为 `str.replace()`，避免提示词中 Python 代码示例的花括号冲突。

### generate.md 优化

1. 明确要求显式 import 所有标准库模块（附带示例）
2. 两个不同类型的输出示例（text + list）
3. 注入 `{output_type}` 占位符，LLM 无需猜测返回类型
4. 要求输出简单直白，不加多余元数据

---

## 三、代码健壮性修复

### Bug 修复列表

| 问题 | 根因 | 修复 |
|------|------|------|
| 全部 RUN_ERR | `eval("process_graph(self.graph.graph)", ns)` 中 `self` 不在 ns | 注入 `G = self.graph.graph.copy()` 到 `ns["G"]` |
| Golden 比对假阳性 | LLM 代码和 golden 共用同一图实例 | 各自独立 `copy()` |
| 自修复重试脏数据 | 首次 exec 部分改写 G 后重试 | 重试前 `ns["G"] = self.graph.graph.copy()` |
| 并行日志丢失 Q1-Q3 | `begin_query()` 用共享实例变量 | 每次返回独立 `QueryLogger` |
| LLM 代码尾随 ` ``` ` | `_extract_code` 未正确处理 markdown fence | 从 `def` 起提取后 strip 尾部 ` ``` ` |
| Benchmark 类型标注错误 | Q17/Q18/Q19 标注为 `text`，golden 实际为 `list`/`table` | 修正为实际类型 |

### 并行执行

`ThreadPoolExecutor` 并行运行 21 个 query，默认 4 workers，约 6x 加速（3 分钟 → 30 秒）。

---

## 四、实验管理与存档

### 实验存档

`scripts/archive.py` 自动创建实验存档：

```bash
python scripts/archive.py malt_s1 --note "说明"
```

产出的 `experiments/{name}_{timestamp}/` 包含：
- `README.md` — 实验条件（约束模式、CoT、自修复参数等）和结果统计
- `logs/` — 完整日志副本
- `prompts/` — 使用的提示词副本

---

## 五、实验结果演变

所有实验为 **malt s1 基线**（全量约束、无 CoT、无验证器、无自修复），1 round：

| 阶段 | 准确率 | RUN_ERR | 主要变化 |
|------|--------|---------|---------|
| 原始实现 | 28.6% | 4 | 原始代码初始状态 |
| 修复 eval namespace | 38.1% | 2 | `self` 不在 ns → 全部 NameError 修了 |
| 用户提示词 v1 | 57.1% | **0** | import 指令 + 两个示例 |
| 用户提示词 v2 | 61.9% | 1 | 精简措辞，去掉冗长例子 |
| + output_type 注入 | 52.4% | 1 | 明确告知期望输出类型 |
| + graph copy 修复 | 52.4% | 1 | 自修复重试用干净图 |

> 注：s1 为单轮运行，结果受 LLM 波动影响，±5% 为正常范围。

### 未解决的 MISMATCH 问题

大部分出现在 Hard 题（Q15-Q21），根因分两类：
1. **判定太严**：Q8（int vs float 字符串）、Q13/Q17（排序差异）、Q18（格式差异）
2. **真差异**：Q2/Q15/Q16/Q19/Q21（图结构或输出内容不同）

---

## 六、Golden Answer 管理

### 数据同步

- 与原始 MeshAgent 代码库（`/home/proleta/Workspace/ori-MeshAgent`）对齐
- MALT: 31 条原始 query 全部匹配，59 条额外变体保留（共 90 条）
- CRG: 22 条全部同步
- TA: 79 条全部同步
- 格式化为独立 `.py` 文件，按出现顺序编号 `1.py` ~ `N.py`

### 向量生成

`scripts/generate_vectors.py` 从 `constraints.json` 调用 DashScope API 重新生成 `constraintVectors.json`。

---

## 七、文件结构总览

```
MeshForge/
├── run.py                      # CLI 入口
├── meshforge/
│   ├── runner.py               # 实验管线（并行执行、图拷贝管理）
│   ├── llm.py                  # LLM 引擎（generate/generate_step/self_debug）
│   ├── prompts.py              # 提示词加载（str.replace 模板引擎）
│   ├── logger.py               # 结构化日志（ExperimentLogger + QueryLogger）
│   ├── constraints.py          # 约束存储（ChromaDB 向量检索）
│   ├── graph.py                # 拓扑加载
│   └── verifier.py             # 不变量验证
├── config/
│   ├── prompts/                # 提示词模板 (.md 文件)
│   ├── experiments.json        # 实验配置
│   ├── tasks.json              # 任务定义
│   └── benchmark_*.json        # Benchmark 查询
├── data/
│   └── {malt,crg,ta}/
│       ├── golden/             # Golden answer (.py 文件 + index.json)
│       ├── constraints.json    # 人类可读约束
│       └── constraintVectors.json  # 预计算向量
├── scripts/
│   ├── archive.py              # 实验存档
│   └── generate_vectors.py     # 向量生成
├── experiments/                # 实验存档目录
│   └── malt_s1_20250625_141144/
└── logs/                       # 运行时日志
```
