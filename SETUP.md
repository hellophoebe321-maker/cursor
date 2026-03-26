# Binance Square Auto-Post — 部署说明

## 1. 环境变量配置

在 `~/.zshrc`（或 `~/.bash_profile`）中添加：

```bash
export ANTHROPIC_API_KEY="your_anthropic_api_key"
export SQUARE_API_KEY="your_square_openapi_key"
export SOCIAL_HYPE_LINK="https://web3.binance.com/..."  # 待产品确认后填入
```

然后 `source ~/.zshrc`。

## 2. A 轨定时任务（每天 09:30 UTC+8 = 01:30 UTC）

```bash
crontab -e
```

添加：
```
30 1 * * * ANTHROPIC_API_KEY=xxx SQUARE_API_KEY=xxx SOCIAL_HYPE_LINK=xxx /usr/bin/python3 /Users/panphoebe/Desktop/Cursor/square_daily.py >> ~/square_daily.log 2>&1
```

或使用环境变量（需先 source ~/.zshrc）：
```
30 1 * * * . ~/.zshrc; python3 /Users/panphoebe/Desktop/Cursor/square_daily.py >> ~/square_daily.log 2>&1
```

验证：`crontab -l`

## 3. C 轨期货监控进程（后台常驻）

```bash
nohup python3 ~/Desktop/Cursor/square_monitor.py > ~/square_monitor.log 2>&1 &
echo "Monitor PID: $!"
```

停止：
```bash
kill $(cat ~/square_monitor.pid)
```

查看日志：
```bash
tail -f ~/square_monitor.log
```

## 4. Dry Run 验证

在配置真实 API Key 前先验证：

```bash
# A+B 轨 dry run
ANTHROPIC_API_KEY=xxx python3 ~/Desktop/Cursor/square_daily.py --dry-run

# C 轨 dry run（3 分钟）
ANTHROPIC_API_KEY=xxx timeout 180 python3 ~/Desktop/Cursor/square_monitor.py --dry-run
```

## 5. 待确认项

- [ ] `SOCIAL_HYPE_LINK` 真实 URL（需测试不触发 Square 20041 错误）
- [ ] `SQUARE_API_KEY` 配置
- [ ] Square API 每日发帖上限向 Square 侧确认（当前假设 10 条）
