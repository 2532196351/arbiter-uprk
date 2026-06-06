# L3 · 跨平台部署封装

ARBITER-UPRK 的 L1 内核是纯文本，可粘到任何 AI。本目录给每个平台的安装位置与一个**紧凑版内核**（用于有字数限制的输入框）。

| 平台 | 怎么装 | 用哪个文本 |
|---|---|---|
| **ChatGPT（自定义 GPT）** | 创建 GPT → Configure → **Instructions** 框（上限约 8000 字符） | 直接粘 `../L1_prompt_kernel/ARBITER-UPRK_Prompt_Kernel_L1.md` 的"内核正文" |
| **ChatGPT（普通自定义指令）** | Settings → Personalization → Custom instructions（每框约 1500 字符） | 粘 `kernel_short.md`（紧凑版） |
| **Gemini（Gem）** | Gem manager → New Gem → **Instructions** | 粘 L1 内核正文（Gemini 指令容量大，放完整版） |
| **Codex / API system prompt** | 作为 system / developer 消息前置 | 短任务用 `kernel_short.md`；复杂项目用完整 L1 |
| **Claude** | 用 L2 skill（`../L2_skill/arbiter-uprk/`），代码加固出口闸 | 见 skill 包 |

说明：各平台行为只是 L1 内核的换皮，协议逻辑一致。所有平台产出都用简体中文。装好后做一次冒烟测试：随便给它一个你不太懂的小决策，看它**有没有先问你能力档和赌注、有没有给"外行如何核查"那一项**——没有就是没装上。
