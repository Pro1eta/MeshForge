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
├── self_debug.md     # 自修复
└── planner.md        # 规划（待适配）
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

以下为 **malt s1 基线**（全量约束、无 CoT、无验证器、无自修复），1 round，4 workers 并行：

| 阶段 | 准确率 | RUN_ERR | 主要变化 |
|------|--------|---------|---------|
| 原始实现 | 28.6% | 4 | 原始代码初始状态 |
| 修复 eval namespace | 38.1% | 2 | `self` 不在 ns → NameError 修复 |
| + 用户提示词 v1 | 57.1% | **0** | import 指令 + 两个示例 |
| + 用户提示词 v2 | 61.9% | 1 | 精简措辞 |
| + benchmark type 修正 | 52.4% | 1 | Q17/Q18/Q19 type 对齐 golden |
| + float 类型 | 61.9% | **0** | Q8 text→float，数值容差比较 |
| + 顺序无关比较 | **66.7%** | 1 | list/table 不检验排序 |
| **最终** | **66.7%** | 1 | 稳定基线 |

### s3（CoT + 自修复）实验

| 阶段 | 准确率 | 说明 |
|------|--------|------|
| 改进 CoT 提示词后 | 未稳定 | `combinations` 等 import 导致崩溃，需改进自修复 |

### DeepSeek 思考模式

原生思考模式（`--thinking`）在 s1 基线上效果不优于手动提示词（57.1% vs 61.9%）。
CoT 模式下思考模式默认关闭（避免 CoT 分解 + 思考双重推理浪费 token）。

### 关键改进项

- **float 输出类型**：Q8 新增 `float` 类型，数值容差 1e-6，不再因 int/float 字符串差异误判
- **顺序无关比较**：`list` 和 `table` 数据行使用 sorted 比较，表头行保持严格匹配
- **代码提取增强**：`_extract_code` 支持 ` ```python ``` ` 包围和 `Answer:` 前缀
- **CoT 提示词重写**：以 `generate.md` 为基底，统一 import 指令和输出规范
- **self_debug 强化**：明确要求"添加缺失的 import"，附带常见遗漏示例
- **完整 traceback**：`error.txt` 存储完整调用链，替代原始的一行摘要

### 未解决的 MISMATCH 问题（s1 基线）

剩余 6 个 MISMATCH（Q2/Q15/Q16/Q17/Q19/Q21），全部为 Hard 题或图操作题：

- Q2/Q15/Q16/Q21：图结构差异（新增/修改节点与 golden 不一致）
- Q17：端口移除逻辑差异（31 vs 25 个端口）
- Q19：表头缺失 + 冗余值类型差异（LLM 有表头/int，golden 无表头/dict）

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
