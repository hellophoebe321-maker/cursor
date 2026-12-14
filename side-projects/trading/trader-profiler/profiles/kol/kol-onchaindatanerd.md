---
id: onchaindatanerd
name: "@OnchainDataNerd"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: na
depth: lite
---

# @OnchainDataNerd — 链上分析 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@OnchainDataNerd](https://x.com/OnchainDataNerd) |
| 活跃市场 | Crypto（BTC, ETH, LINK, ARB, NEIRO）|
| 流派 | 链上分析 + 市场结构/derivatives/内容创作者 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.047） |

## 核心特征

他和典型 TA 交易员最大的区别，是几乎不用传统价格形态来讲故事，而是用钱包、做市商、交易所、OTC、authority 地址之间的资金流来重建市场结构。图片里也不是标准 K 线形态，而是 Arkham/Solscan 式的转账路径、持仓页和来源去向表，说明他的核心 edge 是“谁在转、转去哪、平均成本是多少”。同时他又会把这些链上流与机构、ETF、Hyperliquid 大户、meme 早期钱包收益考古拼在一起，形成一种事件驱动的链上 order-flow 研究框架。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 链上分析 + 市场结构/derivatives/内容创作者 |
| 风险偏好 | undefined |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH, LINK, ARB, NEIRO, PEPE, ASTER |

## 能力标签

- **主要能力**: onchain_signal（Exchange Inflow Bearish）, onchain_signal（Stablecoin Supply Growth）, event_reaction（Etf Flows Proxy）, onchain_signal（Lth Holding）
- **辅助能力**: indicator_rule（Btc Dominance Shift）, regime_classifier（Regime Volatile）, regime_classifier（Regime Trending Down）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_035_exchange_inflow_bearish | 0.97 | 这是他最稳定的框架之一。例子很多："In last 3 hours, @wintermute_t just deposited 9M $ARB (~$14.9M) to #Binance. Last time, $ARB's price d… |
| cap_066_stablecoin_supply_growth | 0.83 | 他明确追踪稳定币增发作为风险资产燃料："Another 1B $USDT was minted 1 hour ago. Since the BTC ETF, a total of 2B $USDT has been minted at #T… |
| cap_040_etf_flows_proxy | 0.78 | 他持续把 ETF/机构钱包流向当作市场需求代理："#Grayscale deposited another 9,434 $BTC($376.5M) to #CoinbasePrime."；"#BlackRock withdrew 2,086… |
| cap_036_lth_holding | 0.62 | 虽然他不是经典链上周期派，但会把持续持有/质押解读为偏多库存信号："#Bitmine transferred 140,400 $ETH (~$281.97M) into #CoinbasePrime for staking. Still d… |
| cap_065_btc_dominance_shift | 0.34 | 他会捕捉资金轮动到山寨/BTC 生态的阶段性叙事，虽然不常直接说 BTC.D："The return of $BTC Ecosystem Since last month, the TVL of staked $BTC ecosystem … |
| cap_047_regime_volatile | 0.31 | 他高度敏感于事件驱动和高波动环境，例如："Since the hack, #Bybit has responsed positively... borrowed $ETH"；"TON's blockchain has been down f… |
| cap_045_regime_trending_down | 0.27 | 当链上大额流向与价格走弱共振时，他会默认偏空解释："Dumping so hard, man"（11,318 BTC 入 Binance）；"Usually, whenever he bought, the price dropped, a… |
| cap_044_regime_trending_up | 0.26 | 当连续提款/增持出现时，他会转为趋势延续式的偏多叙述："It looks like $LINK was accumulated. Within 12 hours, there were 892.46k $LINK (~$15M) withd… |

## 核心交易哲学

> "Dumping so hard, man"

**解读**: 看到超大额 BTC 入所时，他会直接把它解释成即时卖压而不是中性转账。

> "Still diamond hand 💎💎💎"

**解读**: 持续持有、质押、不向交易所转移的巨鲸/机构库存，会被他视作偏多底层支撑。

> "DIP BUYING???"

**解读**: 当鲸鱼在回撤时提款/吸筹，他会用半提问式措辞表达偏多但保留不确定性。

> "Hey #VitalikButerin,  Stop selling $ETH, dude!!!!"

**解读**: 名人/核心人物的钱包卖出会被他视作强叙事信号，值得单独拎出来放大。

## 信心词汇

- **高信心**: `just withdrew`, `deposited`, `accumulated totally`, `still hodls`, `the price dumped 20% when they did the same thing`
- **低信心**: `maybe belongs to`, `may belong to`, `could be`, `It looks like`, `Feels like`

## 独创能力（LLM 涌现）

### Fresh Wallet Accumulation Cluster（新钱包集群吸筹）

识别同一代币在数小时到数天内被多个新钱包反复从交易所提出，并聚合总量、均价、钱包数，作为吸筹信号。

> "Within a week, 2 fresh wallets spent $1.29M for 16.3M $NEIROETH"；"In past 8 hours, 3 fresh wallets withdrew totally 4.66M $ASTER"；图片1里多个 Binance hot 

### Market Maker Inventory Readthrough（做市商库存读穿）

将 Wintermute、GSR、Amber、Cumberland、Jump、Galaxy 等做市商或 OTC 桌相关转账解读为库存建立、派发或场外流动性操作，而不是普通转账。

> "Beside #Wintermute accumulating for $NEIRO_ETH"；"#Wintermute's OTC wallet received 4.655M $SPX (~$4.21M) from a Multi-sig wallet"；图片4显示 Wintermute 持有

### Wallet ROI Archeology（钱包收益考古）

从首笔建仓一路追踪到当前持仓、已实现/未实现收益和持仓均价，以判断该钱包是否属于值得跟踪的聪明钱。

> "2 months ago, this smart money swapped $281k for 4.4M $FWOG & turns his investment into $1.1M (ROI 392%)"；"Yesterday, 'Happytrump.sol' swapped $69.7k

## 评估

- **量化 IC（30d）**: -0.047
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 链上分析体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
