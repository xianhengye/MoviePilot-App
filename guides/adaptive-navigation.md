# iPhone Duo 系统导航与原版隔离

## 两套界面实现

- `ios/MoviePilot/ShellController.swift` 与 `BottomNavigationView.swift` 保留上游 `7e2577fd5d6498421c76197980e9ef8a47fcb4c3` 的原始内容。Python 回归校验 SHA-256，防止 Duo 调整意外改动原版导航。
- `DeviceShellFactory` 在建立认证后的界面时选择实现。只有已确认的 Duo 型号 `iPhone19,4` 使用 `Duo/DuoShellController.swift`；iPhone 18、其他直板机型、iPad 和未知型号使用原版。
- 真机通过 `uname` 获取型号，模拟器使用系统的 `SIMULATOR_MODEL_IDENTIFIER`。不根据屏幕宽度、设备名称或系统版本猜测型号。
- 两套界面通过 `NativeShell` 共用原有登录、WebCoordinator、单一 WebView 和业务通信。协议遵循在独立文件声明，不修改原版界面文件。
- Duo 独立维护导航宿主；上游修复需分别审查并移植到两个实现。新增 Duo 型号须验证后加入策略。

## Duo 使用系统侧边控制区

Duo 使用 `UITabBarController` 管理主入口和 `UISearchTab`，各入口由 `UINavigationController` 管理工具栏。菜单和页面动作声明 `axisBehavior = .verticalPreferred`，自定义根容器通过 `childForPreferredVerticalBarBehavior` 将配置传给活动系统容器。

不另建应用侧边竖栏、不固定右侧宽度、不额外增加底部或侧边安全区。系统将工具栏、Tab bar 和搜索整合到其侧边控制区；折叠外屏及展开分屏时的位置随窗口环境改变。左侧分屏 App 的控件可以位于左外缘，右侧 App 位于右外缘，位置由 UIKit 决定。

选择主入口仍先发送路由意图，等待前端权限守卫确认快照后才更新选中项。搜索继续使用原前端动作。折叠、旋转、分屏只改变同一系统容器的布局，不创建新网页或重登。布局通信读取实际宿主的安全区，不重复扣除系统控制区。

## 官方接口

- [UITabBarController](https://developer.apple.com/documentation/uikit/uitabbarcontroller)
- [UISearchTab](https://developer.apple.com/documentation/uikit/uisearchtab)
- [UIVerticalBarEdge](https://developer.apple.com/documentation/uikit/uiverticalbaredge)
- [preferredVerticalBarBehavior](https://developer.apple.com/documentation/uikit/uiviewcontroller/preferredverticalbarbehavior)
- [Apple HIG — Layout](https://developer.apple.com/design/human-interface-guidelines/layout)

`verticalBarEdge` 表示系统当前偏好的边缘；无需手工重排侧边控件。此方案保留默认 automatic 行为，不按每个页面反复启停系统竖栏。

## 验证

```sh
DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer zsh scripts/test-core.sh
python3 -m unittest discover -s scripts/tests
DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild test \
  -project ios/MoviePilot.xcodeproj -scheme MoviePilot \
  -destination 'platform=iOS Simulator,id=你的模拟器UUID' \
  -only-testing:MoviePilotLayoutTests CODE_SIGNING_ALLOWED=NO
```

合成测试验证系统控制器层级、入口与搜索、单一网页与输入状态保留、路由确认、全屏／浮层禁用，以及非 Duo 仍运行原版。模拟器尺寸测试不能证明 iOS 27.1+ 的真机侧边控制区摆放，折叠和左右分屏必须另行真机验收。

个人签名只用于本机构建，不提交 Team ID、账号、证书或描述文件。


## 2026-11-16 待验证的主线同步

已合入上游 `f72877f5722e499e17de38f5db064b11cff54a18`（1.2.3，build 13），在 Duo 中同步嵌套弹窗转场、多语言菜单及悬浮播放器宿主，保留系统侧边标签栏和搜索宿主修复。非 Duo 导航文件与此上游版本完全一致。

当前仅核心单元测试、Python 检查、语言 bootstrap 测试和 Swift 格式检查通过。Xcode 等待官方下载约 910 MB 的 VLCKit 二进制包；2026-11-16 的代理和直连采样均仅约 13–21 KB/s。模拟器构建、11 项宿主界面测试（包括新增播放器容器测试）、设备构建与新功能真机验收均尚未完成。此分支仅供继续验证，不能作为已验证的续签安装版本。

继续工作时先完成依赖解析并验证校验和，运行 MoviePilotLayoutTests、模拟器 build-for-testing 和个人签名真机构建；确认播放／小窗／嵌套弹窗／语言切换的行为，再将此更新合入适配分支。稳定安装提交仍为 `7bd8e21`。


## 2026-11-23 待验证更新

待验证分支继续同步到上游 `7e2577fd5d6498421c76197980e9ef8a47fcb4c3`（1.2.6），移植系统画中画的宿主显隐、音乐播放及设置菜单合并回调修复，保留独立 Duo 系统标签栏和搜索宿主。上游重写了历史，采用上一已审查上游树到新上游树的三方差异同步，并记录新上游为合并父提交；上游已移除的截图目录同步移除。

168 核心测试、6 Python 检查、3 语言脚本测试、Swift 格式及原版文件一致性检查通过。官方 VLCKit 910 MB 下载本次探测仍约 17 KB/s，Xcode 停留在依赖解析，未完成模拟器构建、11 项 hosted tests 或新版设备构建。不得将此草稿当作验证通过的安装版本。稳定分支仍为 7bd8e21。

上游 1.2.1 已包含 Duo 的系统操作栏处理（`isIPhoneDuo` / `configureDuoSystemOperationBar`），与本 fork 的原生 UITabBarController + UISearchTab 容器不同。后续上游 Duo 变化须单独向用户报告并比较，不能未经明确选择就替换此独立实现。
