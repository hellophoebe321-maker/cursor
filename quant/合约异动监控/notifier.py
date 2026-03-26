import subprocess


def send_mac_notification(title: str, message: str, subtitle: str = "合约异动监控"):
    """通过 osascript 发送 Mac 通知"""
    script = f'''display notification "{message}" with title "{title}" subtitle "{subtitle}"'''
    subprocess.run(["osascript", "-e", script], capture_output=True)


def notify_signal(symbol: str, level: str, message: str):
    level_titles = {
        "L1": f"入池: {symbol}",
        "L2": f"⚡ 做多信号: {symbol}",
        "L3": f"⚠️ 做空预警: {symbol}",
        "L4": f"🔴 做空入场: {symbol}",
    }
    title = level_titles.get(level, symbol)
    send_mac_notification(title=title, message=message)
