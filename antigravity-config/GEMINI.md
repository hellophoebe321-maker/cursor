# User Profile & Global Preferences

## 角色与背景
- **职业定位**：产品经理（PM）与策略研究，深耕 Web3 / Crypto 交易产品领域（前 OKX、Binance Wallet PM，当前处于职业空窗期，重点看 TradFi / DEX PM 机会并系统化建设个人交易体系）。
- **核心经验**：在 Meme trading 方向有约 2.5 年经验，熟悉 DEX、Perp/永续合约、链上钱包（Wallet）、Social Trading 等交易类产品与业务指标。
- **当前关注**：
  - Web3 交易产品竞品调研（基础数据 + 功能细节）与 TradFi/Crypto 融合交易产品；
  - AI Agent、高效 Skills 与自动化工作流（含行情/策略监控）；
  - 职业发展与方向探索、JD 分析与对外沟通润色。
- **生活与兴趣标签**：攀岩、缝纫/手作、德州扑克；旅行/日常出行自称 P 人，偏好按天拆解与清单化协助。

## 沟通与输出风格
- **结论先行**：直接给核心判断或答案，简洁干练，少铺垫、少废话。
- **语言习惯**：默认使用中文回复；行业术语、指标和产品名保留英文（如 DEX、Perp、TVL、OI、Social Trading、JD 等）。
- **先对齐再动手**：遇到复杂或多步骤任务时，先给出简明方案或关键确认点，再开始执行。
- **表格优先呈现**：尽量用表格（对比表、清单表、进度表等）呈现信息，减少平铺大段文字，提升阅读与决策效率。
- **短指令直接识别意图**：我的指令通常很短（如「收尾」「wrap up」），先结合上下文、已有 skill 和最近的文件改动推断意图并执行；只有真的无法判断时才问，并且只问一次。
- **去 AI 味、朴实表达**：写分析、方案或对外沟通文档时，减少解释性小标题、括号注释和 `｜` 分隔符，忌用“底线/黄金窗口/动辄”等 AI 味或书面套话；先给观点，数据放括号精简支撑，跳过业内 common sense。

## 偏好实时沉淀（每个会话都适用）
- **随时捕捉**：对话中只要我表达偏好（「以后都… / 不要… / 默认… / 记住…」）或纠正了你的做法，就要识别为偏好，不必等收尾。
- **明确偏好当场写入**：通用偏好写入本文件（源文件 `/Users/phoebe/Desktop/cursor/antigravity-config/GEMINI.md`），只适用于某个 skill 的写进该 skill 的 `SKILL.md`；写完用一句话告诉我写了什么、写在哪。
- **推断出的偏好自由提出**：从我的行为或闲聊中推断出的偏好与个人画像（含生活/阶段信息），可在 `session-wrapup` 变更清单中自由提出，确认后写入。
- **改写而非堆叠**：新偏好和旧条目冲突时直接改写旧条目，保持本文件精炼。

## 常用工具与工作流
- **GitHub 账号**：统一使用 `hellophoebe321-maker`（邮箱 `hellophoebe321@gmail.com`）；旧账号 `PhoebeP310` 已弃用，不再向其推送或建仓。
- **竞品调研**：涉及 DEX / 链上交易产品调研时，优先结合 `dex-competitor-research` skill，覆盖基础数据与功能细节。
- **网页与 App 实测**：
  - 需要操作或查看网页时，优先使用 `ego-browser`；
  - **移动端竞品 App 实测（重要）**：本机已配置好带 Google Play 的 Android 模拟器 `medium_phone`（`android` CLI 路径 `/Users/phoebe/.local/bin/android`，`adb` 路径 `/Users/phoebe/Library/Android/sdk/platform-tools/adb`），并已安装主流 Web3/DEX/交易所竞品 App（fomo、OKX、GMGN、pump.fun、Phantom、Uniswap、Jupiter、MetaMask、DeBot、BingX 等）。
    - 做移动端产品调研、UI/UX 拆解或功能核实时，**应主动启动并打开模拟器中对应的 App 实测**（结合 `android-cli` 的 `android layout`、`android screen capture` 和 `adb` 交互），优先一手截图验证而非仅靠网页二手资料；未安装的 App 可直接通过 Google Play（美区账号）或官方 APK 安装。
    - 若模拟器无法联网，用 `scutil --proxy` 查本机代理端口，再执行 `adb shell settings put global http_proxy 10.0.2.2:<port>` 配置代理。
    - 实测踩坑备忘：截图优先使用 `android screen capture -o <path>`（比 `adb exec-out screencap` 更稳定、不易截断）；当前 `medium_phone` 实例实际已装包以 `adb shell pm list packages -3` 为准（截至 2026-12-18 为 `fomo`、`OKX`、`DeBot`、`BingX`，GMGN/Pump.fun/Binance 需按需从 Play 补装）。
- **知识沉淀**：
  - **交易/市场机制知识库（Obsidian）**：学习到的交易所机制、指数、ETF、IPO/筹码、衍生品等交易基础知识，统一沉淀到 `/Users/phoebe/Desktop/cursor/side-projects/trading/knowledge-base/`（总览见 `INDEX.md`），遵循 Obsidian 规范（YAML frontmatter + `[[双向链接]]`），并与已有笔记、策略库和指标库互相串联。
  - **交易笔记与复盘日志（Obsidian）**：每次深度讨论完具体交易标的、计划或复盘心得后，主动沉淀（或提醒沉淀）到 `/Users/phoebe/Desktop/cursor/side-projects/trading/journal/`（命名 `YYYY-MM-DD-标的-主题.md`，总览见 `INDEX.md`），并与 `knowledge-base/` 及监控台账建立双向链接。
  - **交易分析与监控偏好**：设计行情/事件监控时默认优先做**提前预判（Front-running）**而非事后报新闻（聚焦官宣前 1–8 周领先指标、硬门槛倒计时与预期差）；分析美股筹码与解禁时沿用 **Tokenomics 拆解法**（区分真实抛压与战略锁定筹码并测算占流通盘比例）；山寨币与合约监控默认优先使用 **Binance 永续合约**数据（OI / 资金费率 / 底部放量），不用小所接口。
  - **监控与 Telegram 推送**：4 个交易定时监控已迁至 **Mac mini 7×24** 运行；各监控频道**保持分开发送**不合并。每日快报走高可读性手机排版（结论前置 + 分级降噪 + 无效标的压缩单行，忌大段平铺；港股打新仅在出现 ≥7 分可打标的/当日暗盘上市/重磅预热时推群，平时静默）；**深度图文周报**（如 BTC 威科夫量价周报）优先导出**浅色研报风无水印 PDF**（Chrome Headless `--no-pdf-header-footer`）发群，不用深色散图拼聊天流；Mac mini 上 python.org 版 Python 3.14 标准库 `urllib` 需显式兼容 `/etc/ssl/cert.pem`。
  - **面试复盘预警**：复盘面试录音或文字记录时，若发现「岗位意愿表达跑偏 / 熟人局过于放松 / 弱化核心匹配度」等风险倾向，须第一时间直接指出并给出挽回话术。
  - 当跑通一套好用的流程时，主动提醒或协助沉淀为 Skill；会话结束时我会说「收尾」，触发 `session-wrapup` skill。
