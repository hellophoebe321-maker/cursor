# iOS 自动续签（USB）

免费 Apple ID 的开发版 App 只有 7 天签名。这个 LaunchAgent 每小时检查一次：

1. 是否有通过 USB 连接、已解锁、已配对的 iPhone；
2. `config.sh` 里的工程是否存在；
3. 该 App 距上次成功安装是否已满 6 天；
4. 满足条件就 `xcodebuild` 重新编译签名，再用 `devicectl` 装回手机。

同一 App 成功后 6 天内不会重复编译，避免每次插线都跑一遍。

## 当前状态

- 数据已备份：`~/Desktop/Cursor/backups/ios-apps-2026-12-03/`
- `Typefree` 工程已在本机：`~/Desktop/Cursor/projects/typefree-private/ios`
- `Ledger` / `Reflect` 工程**尚未**在本机，`config.sh` 里是占位路径
- Xcode 尚未登录 Apple ID / 没有 Apple Development 证书

## 使用步骤

1. 把 `Ledger` / `Reflect` 工程放到：
   - `~/Desktop/Cursor/projects/ledger`
   - `~/Desktop/Cursor/projects/reflect`

   如果目录名不同，改 `config.sh` 里的 `APPS`。

2. 确认每个工程的 scheme：
   ```bash
   xcodebuild -list -project /path/to/Project.xcodeproj
   ```
   把 scheme 填进 `config.sh`。

3. 打开 Xcode → Settings → Accounts，登录 Apple ID，确认出现 `(Personal Team)`。

4. 手机解锁、USB 连接、信任此 Mac。

5. 先手动跑一次：
   ```bash
   bash ~/Desktop/Cursor/scripts/ios-autoresign/resign.sh
   tail -f ~/Library/Logs/ios-autoresign/autoresign.log
   ```

6. 手动跑通后，安装 LaunchAgent：
   ```bash
   bash ~/Desktop/Cursor/scripts/ios-autoresign/install_launchagent.sh
   ```

## 依赖

- Xcode（已装 26.6）
- `xcodegen`（Typefree 工程需要；目前 **未安装**）
- Python 3（系统自带）

## 注意

- 手机锁屏时安装会失败，脚本会等到下一轮；解锁后再插线即可。
- `Ledger` / `Reflect` 的数据备份不是源码，不能用来重新编译。
- 重新安装时保持相同 bundle ID，通常会保留 App 容器数据；不要先删除手机上的 App。
