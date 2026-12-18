# iOS 自动续签配置
#
# 每行格式：
#   显示名|工程目录|Scheme|Bundle ID
#
# - 工程目录：包含 .xcodeproj 或 project.yml 的目录
# - Scheme：Xcode 里的 scheme 名；不确定就先用 xcodebuild -list 看
# - Bundle ID：安装后用于记录续签时间，和手机上的 App 对应
#
# Ledger / Reflect 的工程路径现在还不存在，等从旧 Mac 拷过来后改这里即可。
# Typefree 的工程已经在本机，可以先作为验证项。

APPS=(
  "ledger|$HOME/Desktop/Cursor/side-projects/ledger|Ledger|com.phoebep310.ledger"
  "reflect|$HOME/Desktop/Cursor/projects/reflect|Reflect|com.phoebep310.reflect"
  "typefree|$HOME/Desktop/Cursor/side-projects/typefree-private/ios|Typefree|com.phoebep310.typefree"
)

# 免费签名 7 天过期；留 1 天缓冲，6 天续一次
RENEW_AFTER_SECONDS=518400
