# 期货看板（Futures Dashboard）

**项目路径：** `quant/futures-dashboard/`
**Owner：** Phoebe
**访问地址：** http://localhost:5050
**数据源：** Binance Futures REST API（fapi.binance.com，无需 API Key）
**最后更新：** 2026-04-01

---

## 变更记录

| 版本 | 日期 | 变更内容 |
|------|------|---------|
| v1.0 | 2026-03-24 | 初版；合约选择 + 实时 OI / 价格 / 资金费率 + 多空比 |
| v1.1 | 2026-03-26 | 切换 tab 后回来自动重连 SSE |
| v1.2 | 2026-03-27 | 资金费率增加年化估算 |
| v1.3 | 2026-03-28 | 实时模式用 5m 历史数据预填充图表 |
| v1.4 | 2026-03-29 | 修复非实时模式图表不追加 3s 数据点；实时模式横坐标更新到秒 |

---

## 功能

- 任意 USDT 永续合约搜索切换
- 实时数据（SSE 每 3 秒推送）：
  - OI（持仓量）：数量 + 美元折算
  - 标记价格、指数价格、基差
  - 资金费率（原始 + 年化估算）+ 下次结算倒计时
  - 24h 涨跌幅
  - 主动买卖量比（每 60s 更新，取最近完成的 1m K 线）
- 多空比（每 30s 更新）：
  - 大户持仓多空比
  - 大户账户多空比
  - 全市场多空账户比
- OI 历史图表（5m / 15m / 1h / 4h 可切换，折线图）
- 多空比 Sparkbar（历史 24 条，大户持仓 + 大户账户）

---

## 架构

```
dashboard.html  ← 浏览器，静态文件（Flask 直接 serve）
       ↑ SSE（/stream/<symbol>，每 3s 一帧）
server.py       ← Flask，端口 5050
       ↑
api.py          ← Binance REST 封装（含 retry）
```

### 数据刷新频率

| 字段 | 刷新频率 |
|------|---------|
| OI、标记价格、指数价格、基差、资金费率 | 3s（每帧） |
| 多空比（3 种）、24h 涨跌幅 | 30s |
| 主动买卖量比 | 60s |
| 历史 OI 图表 | 页面加载 + 手动切换周期 |

### API 端点

| 端点 | 说明 |
|------|------|
| `GET /api/symbols?q=` | 搜索 USDT 永续合约列表 |
| `GET /api/history/<symbol>?period=5m` | 初始化 OI 历史图表 |
| `GET /stream/<symbol>` | SSE 实时推流（每 3s） |

---

## 文件结构

```
futures-dashboard/
├── SPEC.md           # 本文档
├── api.py            # Binance REST 封装
├── server.py         # Flask 服务 + SSE 生成器
├── dashboard.html    # 前端单页面
├── requirements.txt  # 依赖（flask, requests）
├── run.sh            # 启动脚本（后台运行）
└── tests/
    ├── test_api.py
    └── test_server.py
```

---

## 启动方式

```bash
cd quant/futures-dashboard
bash run.sh         # 后台启动，端口 5050
# 或直接
python3 server.py
```

---

## 依赖

```
flask
requests
```
