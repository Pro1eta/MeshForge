# MeshForge 改进路线图

以下改进按优先级排列，每一项标注当前问题、目标方案。

---

## 1. CoT 动态化

**当前问题**：CoT 固定为 3 步模板。LLM 先生成 Step 1/2/3 的描述，再逐段填空。步骤间只传**代码文本**，后一步看不到前一步的**执行结果和图状态**。导致可执行率 98% 但逻辑错误率 53%。

**目标方案**：LLM 自己决定需要几步。每步传递 `代码 + exec() 结果 + 图状态摘要`。后一步的 prompt 里注入前一步的实际输出，而非只看到代码字符串。步数不预设上限。

**涉及文件**：`meshforge/llm.py`、`meshforge/runner.py`、`config/prompts.json`

---

## 2. Skill 化工具调用

**当前问题**：原代码的 S5 将 4 段死代码注入 prompt。LLM 抄过来可能抄错，且无关工具污染 prompt 导致 text 题型准确率从 40% 暴跌到 7%。

**目标方案**：定义可验证函数库（`skills/`），每个 skill 是 LLM 可调用的函数。LLM 只写 `result = traverse_children(G, root, target_type)`，不抄实现。Skill 内部逻辑经过单元测试保证正确。prompt 噪音大幅降低。

**涉及文件**：新增 `skills/` 目录、`meshforge/skill.py`、`meshforge/runner.py`

---

## 3. Hybrid Search 约束检索

**当前问题**：纯向量检索取 top-K。在 15 条约束的小库上取 13 条，Query-Specific 形同虚设（S1=S2=40.5%）。网络管理 query 中大量术语有精确匹配关系（`port` ↔ `EK_PORT`），纯向量检索可能漏掉。

**目标方案**：BM25 关键词检索 + 向量检索双路召回 → RRF 融合排序 → 按相似度阈值截断（论文设 0.7）。每个 query 真正只注入 3-5 条相关约束。

**涉及文件**：`meshforge/constraints.py`

---

## 4. 约束演化半自动化

**当前问题**：拒答后记日志，到此为止。工程师需手动分析日志、手写新约束、手动加入 JSON。

**目标方案**：拒答 query + 错误 trace + 被违反的约束 → LLM 根因分析 → 生成候选新约束 → embedding 相似度去重 → 呈现给工程师审核（只需批准/拒绝）。

**涉及文件**：新增 `meshforge/evolution.py`、`meshforge/runner.py`

---

## 5. 模型适配层

**当前问题**：同一套 prompt 模板给所有模型。DeepSeek 更容易缺 import、按命名推断 type、在 text 题型上被 Tools 干扰。GPT-4 这些问题较少。但 prompt 写死了，不区分模型。

**目标方案**：`PromptStore` 加模型适配方法，根据 `model` 参数自动注入补丁提示。例如 DeepSeek 自动追加：
- "Always include all necessary imports in your code."
- "Do not infer node types from names — always read the 'type' attribute."

**涉及文件**：`meshforge/prompts.py`、`config/prompts.json`

---

## 6. 置信度加入约束违反严重性

**当前问题**：$S = w \cdot C_{semantic} + (1-w) \cdot (1 - I/N)$。两项都来自外部信号，需要多次运行才能算。且对逻辑错误的区分能力有限——LLM 可能每次犯同样的逻辑错但输出完全一致（高 $C_{semantic}$），导致高置信度的错误输出。

**目标方案**：加第三项——约束违反的严重性加权。node type 非法 → 严重 → 低置信度。带宽值可能偏差 → 警告 → 中等置信度。不依赖多次运行就能给出置信度估计。

**涉及文件**：`meshforge/runner.py`

---

## 7. 输出格式自动校验

**当前问题**：text 题型在 S5 从 40% 暴跌到 7%。Tools 约束让 LLM 混淆了输出格式（该返回纯文本却返回了 JSON）。

**目标方案**：在生成阶段加格式约束。Output type 已知时（query metadata 标注了 `type: text/list/table/graph`），在 prompt 中显式注入格式要求。输出后检查 `ret['type']` 是否匹配预期，不匹配则触发自修复。

**涉及文件**：`config/prompts.json`、`meshforge/runner.py`
