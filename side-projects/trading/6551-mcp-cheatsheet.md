# 6551 MCP 能力速查

Token: 统一使用 6551.io/mcp 获取的 JWT token
配置: `/Users/panphoebe/Desktop/Cursor/.mcp.json`
源码: `projects/opennews-mcp/` + `projects/opentwitter-mcp/`

---

## OpenNews（13 个工具）

| 工具 | 用途 | 高频场景 |
|------|------|---------|
| `get_news_sources` | 列出所有 84+ 新闻源 | 了解覆盖范围 |
| `list_news_types` | 列出新闻分类（news/listing/onchain/market/prediction/meme） | 了解分类 |
| `get_news_categories` | 免费分类列表 | — |
| `get_hot_news` | 免费热门新闻 | 快速看热点 |
| **`get_latest_news`** | 最新新闻流 | 日常刷新闻 |
| **`search_news`** | 关键词搜索 | "搜 BNB Chain 相关新闻" |
| **`search_news_by_coin`** | 按币种搜 | "SOL 最近有什么新闻" |
| `get_news_by_source` | 按源+类型筛选 | "Bloomberg 的 listing 类新闻" |
| **`get_news_by_engine`** | 按大类筛选（listing/onchain/market） | **上币公告** |
| `search_news_advanced` | 多条件组合搜索 | 精细筛选 |
| **`get_high_score_news`** | AI 高分新闻（默认 ≥70 分） | **交易信号核心** |
| **`get_news_by_signal`** | 按 long/short/neutral 筛选 | "看看做多信号的新闻" |
| `subscribe_latest_news` | WebSocket 实时订阅 | 未来自动推送用 |

### 新闻源分类

- **News**（53 源）：Bloomberg, Reuters, FT, CNBC, CoinDesk, Cointelegraph, The Block, Twitter/X, Telegram, Weibo 等
- **Listing**（9 源）：Binance, Coinbase, OKX, Bybit, Upbit, Bithumb, Robinhood, Hyperliquid, Aster
- **OnChain**（3 源）：Hyperliquid 鲸鱼交易、大仓位、KOL 交易
- **Market**（6 源）：价格变动、资金费率、清算、OI 变化、市场趋势
- **Prediction**（12 源）：AI 信号 — smart money、whale position、insider pattern、correlation 等
- **Meme**（1 源）：Twitter meme coin sentiment

### AI 字段

每条新闻返回：impact score（0-100）、trading signal（long/short/neutral）、双语摘要（EN/ZH）

---

## OpenTwitter（15 个工具）

| 工具 | 用途 | 高频场景 |
|------|------|---------|
| **`get_twitter_user`** | 查用户资料 + 最近推文 | "看看 @wallet 最近发了啥" |
| `get_twitter_user_by_id` | 按 ID 查用户 | — |
| **`get_twitter_user_tweets`** | 拉用户推文列表 | **竞品推文追踪** |
| **`search_twitter`** | 关键词搜推文 | "搜 Binance Wallet 相关推文" |
| **`search_twitter_advanced`** | 高级搜索（时间/语言/转发数等） | 精细搜索 |
| **`get_twitter_follower_events`** | 粉丝变动（涨粉/掉粉） | **竞品增长监控** |
| **`get_twitter_deleted_tweets`** | 删推监控 | **信息差捕捉** |
| `get_twitter_kol_followers` | KOL 的粉丝分析 | KOL profiler 补充 |
| `get_twitter_article_by_id` | 查长文 | — |
| `get_twitter_tweet_by_id` | 查单条推文详情 | — |
| **`get_twitter_watch`** | 查看 watch-list | 管理监控列表 |
| **`add_twitter_watch`** | 添加监控账号 | **加入竞品账号** |
| `delete_twitter_watch` | 移除监控 | — |
| `get_twitter_quote_tweets_by_id` | 查引用推文 | 看讨论热度 |
| `get_twitter_retweet_users_by_id` | 查转推用户 | — |

---

## 常用问法速查

```
# 交易信号
"最新高分新闻"              → get_high_score_news
"上币公告"                  → get_news_by_engine(engine_type="listing")
"看看做多信号"              → get_news_by_signal(signal="long")
"SOL 有什么新闻"            → search_news_by_coin(coin="SOL")

# 竞品监控
"@wallet 最近发了什么"       → get_twitter_user(username="wallet")
"搜 OKX Wallet 相关推文"    → search_twitter(keyword="OKX Wallet")
"OKX 最近删了什么推"         → get_twitter_deleted_tweets(username="wallet")
"看看竞品粉丝变化"           → get_twitter_follower_events(username="wallet")

# Watch-list 管理
"看看我的监控列表"           → get_twitter_watch
"加 @wallet 到监控"          → add_twitter_watch(username="wallet")
```
