# 截屏工具

macOS 截图 / 录屏工具，交互参考飞书截屏：框选后直接在原屏幕上标注，不弹编辑窗口。

基于开源项目 [Snapzy](https://github.com/duongductrong/Snapzy)（BSD 3-Clause）修改，原项目版权声明见 [LICENSE](LICENSE)，原 README 见 [docs/UPSTREAM-README.md](docs/UPSTREAM-README.md)。本项目与原作者无关，也未经其认可。

## 和原版的区别

- **侧边竖栏**：工具竖排在选区旁边，优先放右侧外面，右边不够换左侧，左右都不够就贴着选区内侧右边缘；不挡截图内容。
- **样式一次点选**：颜色 6 色网格平铺，粗细三档、实线 / 虚线、直角 / 圆角各一行，不用弹窗、不用拖滑块。
- **点击区域更大**：工具按钮 36pt，样式按钮 32pt。
- **点选区外面直接完成**：标注完点压暗区域即复制到剪贴板并保存。
- **快捷键**：⌘Z 撤销、⇧⌘Z 重做；Enter / ⌘S 完成，Esc 取消。
- 不再从原作者的更新源自动更新。

## 编译

需要 Xcode 26.2 及以上。本机装不了时，推送到 `feishu-style-inline-toolbar` 分支会触发 GitHub Actions（[.github/workflows/custom-build.yml](.github/workflows/custom-build.yml)），在 macOS 机器上跑原地标注相关测试，并打包出 `截屏工具.app`（ad-hoc 签名），在对应运行记录的 Artifacts 里下载。

安装后第一次运行需要在 系统设置 → 隐私与安全性 → 屏幕录制 里授权。
