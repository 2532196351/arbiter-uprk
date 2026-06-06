# ARBITER-UPRK · 通用项目推理内核

> 一套让 AI 为"不懂该领域的委托人"推进项目、并把每一步降到**外行能抽查**的颗粒度的跨平台认知治理协议。核心理念：只有"外行可核查"的严谨才是有效的严谨。

## 当前状态（诚实声明）

规格 + 全套部署件（L1–L4）已建成、可用、自测通过；但**尚未经过一次真实外部结算（Hard Settlement Run = 0）**，故一切"对现实有效"的主张验证成熟度上限为 **V≤2**，`closure_check` 主灯仍为**红**。唯一现实数据点：1 条已结算的校准预测（GOLD-1H-001，Brier=0.176）。

换句话说：**工具造好了、能用了；"它到底比你自己拍脑袋强多少"还没被现实量过一次。**

## 目录地图

| 目录 | 内容 | 给谁 |
|---|---|---|
| [`1_spec/`](1_spec/) | 设计方案 v1.0（md/docx/pdf）+ 分节源 `sections/` | 想读完整规格 |
| [`2_deployables/`](2_deployables/) | 能装来用的：`L1_prompt_kernel` · `L2_skill` · `L3_platform_packs` · `L4_mcp` | 想用的人 |
| [`3_runpack/`](3_runpack/) | 运行时文件系统：留痕模板 + 数据槽 + 报表（Decision Diff / 控制面板 / HSR 预注册） | 跑一次时 |
| [`4_history/`](4_history/) | 演进史：v0.1–v0.5 日志、两份审计、早期概念稿 | 想看推理链怎么来的 |
| [`5_review/`](5_review/) | **外部审查文档**（审查者入口） | 外部审查者 |

## 给外部审查者

直接读 **[`5_review/ARBITER-UPRK_external_review.md`](5_review/)** —— 自包含，含设计逻辑、关键机制（可攻击颗粒度）、诚实自评、已知缺陷预先暴露、以及"怎么审"的抽查清单。

**30 秒抽查（不依赖任何解释）：** 打开 [`3_runpack/calibration/scorecard.csv`](3_runpack/calibration/scorecard.csv)，随机挑一条已过期预测问"结算了吗、Brier 多少"；或打开 [`3_runpack/reports/control_panel.md`](3_runpack/reports/control_panel.md)，看那盏 closure 灯是不是还红着。这两处一查，就知道这套东西是"在运转"还是"只在文档里"。

## 三种读法

- **想用** → `2_deployables/L1_prompt_kernel/`，复制内核正文粘到任意 AI 即可用。
- **想审** → `5_review/`。
- **想深读原理** → `1_spec/ARBITER-UPRK_设计方案_v1.0.md`（或 .pdf）。

## L1–L4 是什么

| 层 | 是什么 | 位置 |
|---|---|---|
| L1 提示词内核 | 纯文本，任意 AI 可粘（Layer 0 真理之源） | `2_deployables/L1_prompt_kernel/` |
| L2 skill | Claude 用，把可确定化检查硬化为代码 | `2_deployables/L2_skill/`（`.skill` + `arbiter-uprk/` 源） |
| L3 平台封装 | GPT/Gemini/Codex 安装包 + 紧凑内核 | `2_deployables/L3_platform_packs/` |
| L4 MCP | 7 个计算工具（Brier/信度α/封闭判据等），需 `pip install mcp` | `2_deployables/L4_mcp/` |
