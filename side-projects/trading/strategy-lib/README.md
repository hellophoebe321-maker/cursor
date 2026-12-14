# Strategy Library

交易策略库。记录"怎么交易"，与 trader-profiler（记录"谁在交易"）互补。

## 结构

```
strategy-lib/
  strategies/
    _template.md          # 策略模板
    {策略名}.md           # 单个策略档案
  images/                 # 策略配图（中文命名）
  README.md               # 本文件（索引）
```

## 数据来源

主要来源：[Minara 文章 — We found 21 money-printers after backtesting 236 TradingView strategies](https://minara.ai/)

回测条件：HyperLiquid 真实手续费（maker 0.015%, taker 0.045%），$10,000 起始资金，逐笔交易对齐验证。

## 策略索引

| 策略 | 类别 | 市场 | 时间框架 | 表现 |
|------|------|------|---------|------|
| [BTC Mean Reversion RSI 20/65](strategies/btc-mean-reversion-rsi.md) | 均值回归 | CEX合约/现货 | 15m | +204.6% APR · Tier 1 #1 |
| [波动率突破系统](strategies/波动率突破系统.md) | 趋势/动量 | CEX合约/现货 | 1H | +124.6% APR · Tier 1 #2 |
| [SuperTrend AI 自适应](strategies/SuperTrend-AI自适应策略.md) | 趋势跟踪 | CEX合约/现货 | 4H | +60.2% APR · Tier 1 #3 |
| [BB 上轨突破做空](strategies/BB上轨突破做空.md) | 均值回归 | CEX合约 | 1H | +48.1% APR · Tier 1 #4 |
| [SuperTrend 趋势策略](strategies/SuperTrend趋势策略.md) | 趋势跟踪 | CEX现货 | 1D | +35.6% APR · Tier 1 #5 |
| [企鹅波动率状态](strategies/企鹅波动率状态策略.md) | 趋势/动量 | CEX合约/现货 | 1D | +34.5% APR · Tier 1 #6 |
| [MACD 零轴策略](strategies/MACD零轴策略.md) | 动量 | CEX现货 | 1D | +34.5% APR · Tier 1 #7 |
| [CDC MACD 固定金额](strategies/CDC-MACD固定金额策略.md) | 趋势跟踪 | CEX合约/现货 | 1D | +34.5% APR · Tier 1 #8 |
| [Hash 动量策略](strategies/Hash动量策略.md) | 动量 | CEX合约/现货 | 4H | +32.8% APR · Tier 1 #9 |
| [月相多空策略](strategies/月相多空策略.md) | 日历驱动 | CEX合约/现货 | 1H | +29.9% APR · Tier 1 #10 |
| [7/19 EMA 交叉策略](strategies/7-19-EMA交叉策略.md) | 趋势跟踪 | CEX合约/现货 | 30m | +28.4% APR · Tier 1 #11 |
| [RSI 超买做多策略](strategies/RSI超买做多策略.md) | 动量延续 | CEX合约/现货 | 4H | +24.3% APR · Tier 1 #12 |
| [SMA 50/200 + RSI 策略](strategies/SMA50-200均线RSI策略.md) | 趋势跟踪 | CEX现货 | 1D | +23.5% APR · Tier 1 #13 |
| [Kadunagra 枢轴 SuperTrend](strategies/Kadunagra枢轴SuperTrend策略.md) | 趋势跟踪 | CEX合约/现货 | 4H | +23.2% APR · Tier 1 #14 |
| [ETH Keltner 突破策略](strategies/ETH-Keltner突破策略.md) | 趋势跟踪 | CEX合约/现货 | 4H | +21.0% APR · Tier 1 #15 |
| [Hash SuperTrend 策略](strategies/Hash-SuperTrend策略.md) | 趋势跟踪 | CEX合约/现货 | 4H | +15.2% APR · Tier 1 #16 |
| [Crypto LONG PY 策略](strategies/Crypto-LONG-PY策略.md) | 均值回归 | CEX合约/现货 | 5m | +12.2% APR · Tier 1 #17 |
| [Oleg 趋势策略](strategies/Oleg趋势策略.md) | 趋势跟踪 / 动量 | CEX合约/现货 | 15m | +10.9% APR · Tier 1 #18 |
| [每日定时多空策略](strategies/每日定时多空策略.md) | 日历 / 时间驱动 | CEX合约 | 5m | +10.8% APR · Tier 1 #19 |
| [Qullamagi EMA 突破策略](strategies/Qullamagi-EMA突破策略.md) | 趋势跟踪 / 动量突破 | CEX合约 | 1H | +10.5% APR · Tier 1 #20 |
| [Kalman 滤波突破策略](strategies/Kalman滤波突破策略.md) | 趋势跟踪 / 量化信号处理 | CEX合约/现货 | 15m | +10.1% APR · Tier 1 #21 |
| [OI 异动监控策略](strategies/OI异动监控策略.md) | 链上信号 / 量化 | CEX合约 | 日内~波段 | A9 v3 在线运行；逆向自 OpenNews |
| [链上识庄策略](strategies/链上识庄策略.md) | 链上信号 | 链上(DEX) | 波段~中长线 | 六维信号框架判断庄家阶段 |
| [Alpha 合约交集筛选](strategies/Alpha合约交集筛选策略.md) | 量化 / 链上信号 | CEX合约+现货 | 日内~波段 | Alpha×合约交集找小市值标的 |
| [妖币回撤做空策略](strategies/妖币回撤做空策略.md) | 量化 / 事件驱动 | CEX合约 | 超短线(1h) | 暴涨回撤做空弃盘点；AI Autoresearch 验证 |
| [CoinAnk 资金流选币](strategies/CoinAnk资金流选币策略.md) | 链上信号 / 资金流 | CEX合约/现货 | 日内~波段 | 资金占比异常+多空轧空信号；$5M~$50M 小市值 |
| [妖币猎手](strategies/妖币猎手-完整逆向.md) | 量化 / 链上信号 | 链上+CEX | 日内~波段 | 逆向：完整系统架构+4信号+评分引擎+A9参考 |
| [200W MA 价值区](strategies/200W-MA价值区策略.md) | 均值回归 / 周期 | CEX现货 | 中长线(周级+) | IC +0.178 · 最强因子 · KOL 蒸馏 |
| [四年周期](strategies/四年周期策略.md) | 周期 / 宏观择时 | CEX现货/合约 | 中长线(月级+) | IC +0.146 · 减半周期 · KOL 蒸馏 |
| [OHLC 锚定框架](strategies/OHLC锚定框架策略.md) | 结构 / 日内+波段 | CEX合约 | 日内~波段 | IC +0.109 · 周开盘做S/R · KOL 蒸馏 |
| [黄金反向](strategies/黄金反向策略.md) | 宏观 / 跨资产 | CEX合约 | 波段(周级) | IC -0.181(反向) · 黄金涨BTC跌 · KOL 蒸馏 |
| [均线金叉](strategies/均线金叉策略.md) | 指标规则 / 趋势确认 | CEX现货/合约 | 中长线(月级+) | IC +0.065 · 83% hit(n=12) · KOL 蒸馏 |
| [趋势下行识别](strategies/趋势下行识别策略.md) | 市场状态 / 做空过滤 | CEX合约 | 波段~中线 | IC +0.098 · 60% hit(n=658) · KOL 蒸馏 |
| [Toni-xie 仓库分析](strategies/Toni-xie仓库分析.md) | 外部仓库分析 | CEX合约+现货 | — | 数据聚合工具集；A9 数据层升级参考 |
| [Hunt Titan 多信号合约机器人](strategies/Hunt-Titan多信号合约机器人.md) | 链上信号/量化/动量 | CEX合约 | 日内~波段 | 四路信号综合评分；@0x515151；lana 启发 |
| <!-- 新增策略时在此追加一行 --> | | | | |

## 用法

1. 复制 `strategies/_template.md` 建新策略
2. 填写核心逻辑、进出场规则、风控
3. 实战后补充实战记录
4. 在 trader-profiler 中关联使用该策略的交易员

## 类别速查

- **趋势跟踪**: 顺势而为，大赚小亏
- **均值回归**: 超买/超卖反转
- **动量**: 追强势标的
- **套利**: 价差收敛
- **事件驱动**: 新闻/上币/解锁等事件
- **链上信号**: 聪明钱/巨鲸/资金流
- **量化**: 程序化执行
