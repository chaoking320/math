# 智擎数学 App — 从入门到精通

> 版本：v1.0（WebView 壳） | 跨平台：安卓 + iOS | 框架：Flutter

```
   ___        _   ___  _
  / _ \      | | / _ \(_)_ __   ___
 | | | |_   _| |/ /_\ \ | '_ \ / _ \
 | |_| | | | | |  _  | | | | |  __/
  \___/ \_,_|_|_| |_|_|_|_| |_|\___|
```

这是一个基于 **Flutter** 的跨平台数学学习 App，从现有的数学网站（`math.shanyiai.site`）出发，用 **WebView 壳** 模式快速交付给女儿暑假使用。未来可平滑迁移到原生组件，扩展错题本、进度追踪、小程序等能力。

---

## 📖 目录

- [第一章：认识项目](#第一章认识项目)
- [第二章：开发环境搭建](#第二章开发环境搭建)
- [第三章：项目架构详解](#第三章项目架构详解)
- [第四章：各模块详解](#第四章各模块详解)
- [第五章：编译打包](#第五章编译打包)
- [第六章：发布与安装](#第六章发布与安装)
- [第七章：常见问题](#第七章常见问题)
- [附录：命令速查表](#附录命令速查表)

---

## 第一章：认识项目

### 1.1 项目定位

| 维度 | 说明 |
|------|------|
| **核心用户** | 即将升五年级的女儿（后续覆盖初中/高中） |
| **使用场景** | 暑假日常学习、碎片化复习、知识点查阅 |
| **当前状态** | v1.0 纯内容浏览，无需账号，无需后端 |
| **设计原则** | 内容源唯一（知识点 MD 文件），App/网站/小程序 都是呈现端 |

### 1.2 技术栈

| 层 | 技术 | 版本 | 作用 |
|---|------|------|------|
| 框架 | Flutter | 3.4+ | 跨平台 UI 框架，一套代码编译安卓 + iOS |
| 语言 | Dart | 3.x（随 Flutter） | 面向对象语言，类似 Java/TS 双风格 |
| WebView 内核 | webview_flutter | ^4.10.0 | 加载现有 HTML 网站，保留 KaTeX/主题/练习折叠 |
| 状态管理 | provider | ^6.1.2 | 主题状态跨组件共享 |
| 持久化 | shared_preferences | ^2.3.2 | 记忆用户主题偏好 |
| 网络检测 | connectivity_plus | ^6.0.5 | 离线/在线状态感知 |
| 动画 | animate_do | ^3.3.0 | 启动页数学符号漂浮动画 |

### 1.3 内容架构

```
知识点 MD 源文件（32 册） ← 唯一真理源
    ├── generate_site.py → 静态 HTML 网站
    │     └── 部署到 math.shanyiai.site（腾讯云 Nginx）
    │           └── 被本 App 的 WebView 加载
    └── 未来 → Flutter 原生渲染器直接解析 MD
          └── 小程序（Taro）也解析同一份 MD
```

### 1.4 为什么选「WebView 壳」模式？（技术决策）

这是经过对**四大技术路线**（PWA / 微信小程序 / Taro 跨端 / Flutter）深入对比后的选择。核心权衡逻辑：

```mermaid
graph LR
    A[第一原则：暑假快速交付给女儿用] --> B{复用什么？}
    B --> C1[已有完整 HTML 网站<br/>32册知识点<br/>KaTeX 公式 OK]
    B --> C2[重新写一套 UI<br/>从零渲染 Markdown]
    C1 --> D[方案：WebView 壳<br/>Flutter + WebView<br/>1天出包]
    C2 --> E[方案：全原生<br/>Flutter 原生组件<br/>2-4周出包]
    D --> F{选哪种？}
    E --> F
    F --> |寒假前要能用| G[WebView 壳 ✓]
    F --> |有余力再升级| H[逐步替换为原生组件]
```

**关键决策因素**：

1. **速度优先**：32 册知识点的 MD→HTML→KaTeX 渲染已经完美运作，WebView 壳 1 天交付，全原生需要 2-4 周才能重现同样效果
2. **零内容改动**：以后网站内容更新（修改 MD 并重新 `generate_site.py`），App 内下拉刷新即同步，无需重新打包
3. **过渡自然**：Flutter WebView 壳后续迁移到原生组件是**逐页面替换**，不会推翻重来（见 `未来计划.md`）

---

## 第二章：开发环境搭建

### 2.1 环境清单

| 工具 | 作用 | 安装方式 |
|------|------|---------|
| **Flutter SDK** | 编译为安卓/iOS 安装包 | 手动解压 zip |
| **Git** | Flutter 工具链依赖 | 官方安装包 |
| **Android Studio** | 安卓 SDK + 编译工具 | 官方安装包 |
| **Xcode（仅 macOS）** | iOS 打包工具 | App Store 免费下载 |

### 2.2 Flutter 安装（Windows）

```mermaid
flowchart TD
    A[下载 Flutter SDK zip] --> B[解压到 D:/flutter]
    B --> C[把 D:/flutter/bin 加到系统 PATH]
    C --> D[下载 Android Studio]
    D --> E[Android Studio 自动下载 SDK]
    E --> F{运行 flutter doctor}
    F --> |全部绿色✓| G[准备完成]
    F --> |有红色✗| H[按提示修复]
    H --> F
```

**详细步骤：**

**① 下载 Flutter SDK**
```powershell
# 或浏览器打开：https://docs.flutter.dev/get-started/install/windows
# 下载 flutter-*-windows.zip（约 1.2GB）
```

**② 解压到 D 盘根目录**
```
D:\flutter\bin     # 这就是我们要的路径
```

**③ 配置系统 PATH（图形界面）**
1. `Win + S` → 搜索「编辑系统环境变量」→ 打开
2. 点「环境变量」→ 在「用户变量」找 **Path** → 双击
3. 点「新建」→ 输入 `D:\flutter\bin` → 确定
4. 三个窗口都点确定

**④ 验证**
```powershell
# 关闭当前 PowerShell，重新打开一个
flutter --version
# 看到 Flutter 3.x.x + Dart 3.x.x 即成功
```

### 2.3 Android Studio 安装

1. 下载：https://developer.android.com/studio
2. 双击安装 → 路径保持默认 `C:\Program Files\Android\Android Studio`
3. 首次打开 → 选 **Standard** 安装 → 自动下载 Android SDK（约 634 MB）
4. 验证：
```powershell
# 设置环境变量（自动找 SDK 路径）
[Environment]::SetEnvironmentVariable("ANDROID_HOME", "$env:LOCALAPPDATA\Android\Sdk", "User")
# 重开 PowerShell
flutter doctor
# 看到 [✓] Android toolchain 即为通过
```

### 2.4 完整环境验证

```powershell
flutter doctor
```

期望输出（全部 ✅）：

```
[✓] Flutter (Channel stable, 3.x)
[✓] Windows Version (10/11)
[✓] Android toolchain (SDK 34.x)
[✓] Chrome (web 调试可选)
[!] Android Studio (已装，可装模拟器提升体验)
[✓] Connected device (No device detected — 连上手机后显示)
```

> ⚠️ 如果 `flutter doctor` 提示 `Unable to find bundled Java version`，不影响打包 APK，只是 Android Studio 内部提醒，可忽略。
>
> ⚠️ 如果在国内网络环境下 `flutter pub get` 太慢，可在 PowerShell 中设置镜像：
> ```powershell
> $env:PUB_HOSTED_URL = "https://pub.flutter-io.cn"
> $env:FLUTTER_STORAGE_BASE_URL = "https://storage.flutter-io.cn"
> # 然后跑 flutter pub get
> ```

---

## 第三章：项目架构详解

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────┐
│              智擎数学 App (math_app)               │
├─────────────────────────────────────────────────┤
│  main.dart                                       │
│  ├── Provider<ThemeProvider>  ← 注入主题状态      │
│  └── MaterialApp(theme/darkTheme/themeMode)       │
│         │                                         │
│         ▼                                         │
│  SplashPage ◄── 启动页（2.5s）+ 动画               │
│    │  Timer → pushReplacement                     │
│    ▼                                              │
│  HomePage ◄── 主页（WebView 壳）                   │
│    ├── AppBar（渐变 + 进度条 + 刷新 + 主题切换）   │
│    ├── Drawer（抽屉式学段导航）                    │
│    ├── WebView（加载 math.shanyiai.site）          │
│    ├── LoadingShimmer（加载遮罩）                  │
│    └── OfflineView（离线检测 + 重连）             │
└─────────────────────────────────────────────────┘

数据流：
  ThemeProvider ──持久化──→ SharedPreferences（下次启动恢复）
  Connectivity  ──监听──→ OfflineView 显示/隐藏
  WebView       ──加载──→ math.shanyiai.site（网站内容）
```

### 3.2 文件结构与职责

```
math-app/
│
├── pubspec.yaml                # 项目配置：名称、版本、依赖、资源
│
├── lib/                        # ★ 所有源代码 ★
│   ├── main.dart               # 应用入口：注入 Provider，启动 MaterialApp
│   ├── config/
│   │   └── app_config.dart     # 全局常量：网站地址、App 名称、标语
│   ├── data/
│   │   └── grade_nav.dart      # 学段导航数据：小学/初中/高中/大学 列
│   ├── theme/
│   │   └── app_theme.dart      # 深浅主题定义（颜色/字体/组件样式）
│   ├── providers/
│   │   └── theme_provider.dart # 主题状态管理（切换 + 持久化）
│   ├── pages/
│   │   ├── splash_page.dart    # 启动页：Logo 动画 + 数学符号漂浮
│   │   └── home_page.dart      # 主页：WebView + AppBar + 抽屉 + 离线
│   └── widgets/
│       ├── loading_shimmer.dart # 加载遮罩（防止白屏）
│       └── offline_view.dart   # 离线提示页
│
├── android/                    # 安卓平台工程（flutter create 生成）
│   └── app/src/main/AndroidManifest.xml  # 权限声明
│
├── ios/                        # iOS 平台工程（flutter create 生成）
│   └── Runner/Info.plist       # iOS 配置（签名/URL Scheme/ATS）
│
├── assets/                     # 资源目录（当前仅放占位 README）
│
├── setup.ps1                   # Windows 一键初始化脚本
├── setup.sh                    # macOS/Linux 一键初始化脚本
│
├── README.md                   # 本文件（开发指南）
├── 安装说明书.md                # 用户端安装指南
└── 未来计划.md                  # v1→v4 演进路线
```

### 3.3 技术原理详解

#### 3.3.1 Provider 状态管理

Flutter 的哲学：**Everything is a Widget**。状态管理就是解决「多个 Widget 怎么共享同一份数据」的问题。

```mermaid
graph LR
    A[main.dart<br/>ChangeNotifierProvider] --> B[ThemeProvider]
    B --> C[Consumer<br/>在 home_page.dart]
    B --> D[Consumer<br/>在 app_theme.dart]
    C -->|用户点击主题按钮| B
    D -->|读取 themeMode| E[MaterialApp]
    B -->|写入| F[SharedPreferences]
```

**Provider 的工作原理**：
- `ThemeProvider` 继承 `ChangeNotifier`，状态变化时调用 `notifyListeners()`
- 用 `Consumer<ThemeProvider>` 包裹需要响应主题变化的组件
- 数据流向：**用户操作 → Provider 修改状态 → notifyListeners → 所有 Consumer 重建**

#### 3.3.2 WebView 与网站的互动

```
  App 端                         网站端
┌──────────────┐             ┌───────────────┐
│  AppBar      │             │               │
│  (原生 UI)   │             │  KaTeX 公式    │
│  进度条      │  WebView    │  暗黑/亮色    │
│  抽屉导航    │ ──────────→ │  练习折叠     │
│  离线检测    │             │  响应式布局    │
│  主题切换    │             │               │
└──────────────┘             └───────────────┘
```

**关键理解**：
- App 只负责**壳**（AppBar、导航、主题切换、离线检测）
- **内容层**全部由 WebView 加载的网站负责
- 网站升级 KaTeX 版本、增加练习题、改布局 → App 零改动，刷新即同步
- 这叫 **Shell + Content 分离架构**，是混合开发的标准模式

#### 3.3.3 主题系统

```
         App 主题（Flutter 原生）            网站主题（CSS）
         ┌──────────────────┐            ┌──────────────────┐
         │ MaterialApp      │            │ math.shanyiai    │
         │  themeMode        │  无同步    │  .site           │
         │  darkTheme        │ ────────→ │  暗黑主题 CSS    │
         │  lightTheme       │            │  亮色主题 CSS    │
         └──────────────────┘            └──────────────────┘
           ↑ 用户点击 AppBar 主题按钮
           ↓ 持久化到 SharedPreferences
```

**当前局限性**：App 的主题切换与网站的主题切换是独立的（网站有自己的暗黑按钮）。未来可以通过 JavaScript 桥接（`WebViewController.runJavaScript()`）实现一键同步。

#### 3.3.4 离线检测机制

```mermaid
sequenceDiagram
    participant App as App 启动
    participant C as Connectivity
    participant W as WebView
    App->>C: checkConnectivity()
    C-->>App: ConnectivityResult
    App->>W: 有网 → 加载网站
    App->>C: 监听 onConnectivityChanged
    C-->>App: 离线事件
    App->>App: setState → 显示 OfflineView
    App->>App: 离线 → 隐藏 WebView
    Note over App: 用户在 OfflineView 点「重新连接」
    App->>C: checkConnectivity()
    C-->>App: 已恢复
    App->>W: reload()
```

**关键设计**：
- 不阻塞启动（异步检测），网不好时先显示 LoadingShimmer
- 离线是无 UI 状态的（WebView 被 OfflineView 完全替代），不存在「页面加载一半断网」的尴尬
- 重连后自动 `reload()` 确保内容是最新的

---

## 第四章：各模块详解

### 4.1 入口：`main.dart`（30 行）

```dart
// 应用的根组件
void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => ThemeProvider(),
      child: Consumer<ThemeProvider>(
        builder: (context, theme, _) => MaterialApp(
          title: '智擎数学',
          // 主题与 Flutter 原生组件（AppBar/按钮/卡片）的配色
          theme: AppTheme.light(),
          darkTheme: AppTheme.dark(),
          // 由 ThemeProvider 决定使用哪个主题
          themeMode: theme.mode,
          // 第一个页面：启动页
          home: const SplashPage(),
        ),
      ),
    );
  }
}
```

**代码逻辑链**：
1. `runApp` 启动 → 创建 `MyApp` Widget
2. `ChangeNotifierProvider` 创建 `ThemeProvider` 实例，注入到整个组件树
3. `Consumer` 订阅 `ThemeProvider` 的变化 → 当主题切换时重建 `MaterialApp`
4. `MaterialApp` 根据 `themeMode`（system/light/dark）选择主题
5. 第一个页面是 `SplashPage`

### 4.2 启动页：`splash_page.dart`（主逻辑）

**设计目标**：2.5 秒内营造「眼前一亮」的第一印象。

**动画细节**：

| 元素 | 动画 | 时序 |
|------|------|------|
| 背景 | 纯色品牌紫 | 0ms 常亮 |
| Logo 卡片 | FadeInDown（弹性下落） | 0-800ms |
| App 名称 | FadeInUp（上滑淡入） | 0-800ms |
| 标语 | FadeInUp（稍延迟） | 250-1050ms |
| π ∑ √ ∞ 等符号 | FadeIn（漂浮淡入） | 0-600ms 交错 |
| 跳转主页 | Timer 触发 pushReplacement | 2500ms 后 |

**重点理解 `Timer + pushReplacement`**：
```dart
Timer(const Duration(milliseconds: 2500), () {
  Navigator.of(context).pushReplacement(
    MaterialPageRoute(builder: (_) => const HomePage()),
  );
});
```
- `pushReplacement`：**替换**当前页面，不是叠加。用户无法返回到启动页（按返回键会退出 App 而不是回到启动页）。
- 2.5 秒 = 所有动画完成的时间，刚好卡点。

### 4.3 主页：`home_page.dart`（核心）

这是最复杂的页面，理解了它等于理解了整个 App。

**生命周期**：

```mermaid
sequenceDiagram
    participant U as 用户
    participant H as HomePage
    participant W as WebViewController
    participant A as AppBar
    participant D as Drawer

    H->>H: initState()
    H->>W: 创建 WebViewController
    W->>W: 配置 NavigationDelegate
    W->>W: loadRequest(homeUrl)
    H->>H: 启动 Connectivity 监听
    W-->>WebView: 开始加载
    WebView-->>A: onProgress → 更新进度条
    WebView-->>A: onPageFinished → 更新标题
    Note over A: 标题取自网页 <title>
    U->>A: 点击 ☰ 菜单
    A-->>D: 打开 Drawer
    U->>D: 点击「六年级上册」
    D-->>W: loadRequest(网址)
    U->>A: 点击 🌙/☀️
    A-->>H: ThemeProvider.toggle()
    U->>A: 点击 ↻
    A-->>W: reload()
```

**关键函数解析**：

```dart
// 1. 初始化 WebView 控制器
_controller = WebViewController()
  // 允许执行 JavaScript（网站依赖 JS 渲染 KaTeX、折叠效果）
  ..setJavaScriptMode(JavaScriptMode.unrestricted)
  // 导航事件监听
  ..setNavigationDelegate(
    NavigationDelegate(
      onProgress: (p) => setState(() => _progress = p),  // 加载进度 0-100
      onPageStarted: (_) => setState(() => _isLoading = true),
      onPageFinished: (_) async {
        // 读取网页 <title> 显示在 AppBar
        setState(() => _isLoading = false);
        final t = await _controller.getTitle();
        if (t != null && t.isNotEmpty) setState(() => _title = t);
      },
    ),
  )
  // 加载首页
  ..loadRequest(Uri.parse(AppConfig.homeUrl));
```

```dart
// 2. 离线检测
//    connectivity_plus 会监听 4G/WiFi/以太网 连接变化
//    onConnectivityChanged 是 Stream，用 listen 持续监听
void _updateOffline(List<ConnectivityResult> results) {
  setState(() {
    _isOffline = results.contains(ConnectivityResult.none) || results.isEmpty;
  });
  // setState 触发 build() 重建 → 若离线则显示 OfflineView 而非 WebView
}
```

### 4.4 配置中心：`app_config.dart`

```dart
// ★ 整个 App 唯二的配置点：
//    1. siteBaseUrl — 换网站地址
//    2. appName / appTagline — 换品牌名
class AppConfig {
  static const String siteBaseUrl = 'https://math.shanyiai.site';
  static const String appName = '智擎数学';
  static const String appTagline = '从小学到大学的数学学习助手';
  static const String homeUrl = '$siteBaseUrl/';
}
```

**如果以后改了域名**（比如从 `math.shanyiai.site` 迁移到 `math.xxx.com`），**只需要改这一个文件第 7 行的 URL，整个 App 的首页和所有导航链接全部生效**。

### 4.5 导航数据：`grade_nav.dart`

这是 App **唯一的 UI 数据文件**。设计原则：

- **与网站目录结构严格一一对应**：`path` 的值直接拼接到 `siteBaseUrl` 后
- `GradeSection` = 一个学段（小学/初中/高中/大学）
- `GradeItem` = 一个年级/册次（六年级上册 → `初中/六年级上册-知识点.html`）

**扩展方法**：如果新增一册，只需在这里加一行，App 内自动出现在抽屉菜单。

### 4.6 主题：`theme_provider.dart` + `app_theme.dart`

**为什么用 Provider 而不是 setState？**

- 主题状态需要在**多个页面之间共享**（启动页 → 主页的 AppBar 主题按钮）
- Provider 把状态提升到 `MaterialApp` 的父级，整个 App 的组件树都能读到

**持久化流程**：
```
用户点击主题按钮
    → ThemeProvider.toggle()
        → setState() + notifyListeners() // 立即切换主题
        → SharedPreferences.setString()  // 异步持久化
下次启动
    → ThemeProvider._load()
        → SharedPreferences.getString()  // 从磁盘读取
        → setState()                      // 恢复主题
```

---

## 第五章：编译打包

### 5.1 编译原理速览

```
Flutter / Dart 源码
      │
      ├── flutter build apk ──→ Dart → AOT 编译 → ARM 二进制
      │                          + Android Gradle 打包 → .apk
      │
      ├── flutter build ios  ──→ Dart → AOT 编译 → ARM 二进制
      │                          + Xcode 签名打包 → .ipa
      │
      └── flutter build web  ──→ Dart → JS 编译 → HTML/CSS/JS
                                 （本 App 不用）
```

**AOT（Ahead-of-Time）**：Flutter 的 Dart 代码不是在手机上解释执行的，而是**提前编译成本地机器码**（ARM 指令），启动速度接近原生。

### 5.2 安卓打包

#### 5.2.1 生成 APK（开发版 → 直接发给女儿）

```powershell
cd D:\Workspace\mine\数学\math-app

flutter build apk --release
```

| 参数 | 说明 |
|------|------|
| `--release` | 生产模式（开启 AOT 编译、代码压缩） |
| 省略 `--release` | 调试模式（体积大、有调试符号，不能分发） |

**产物路径**：
```
math-app/build/app/outputs/flutter-apk/app-release.apk
```

**APK 签名说明**：
- 上述命令会用 **debug 签名**（Flutter 自动生成的调试密钥）
- 正式上架 Google Play 需要**自己的签名密钥**（见下文）

#### 5.2.2 生成 App Bundle（上架 Google Play）

```powershell
flutter build appbundle --release
```

**产物**：`build/app/outputs/bundle/release/app-release.aab`

> 安卓上架渠道建议：Google Play 务必用 AAB 格式（APK 格式会被拒），国内各商店（华为/小米/OPPO）用 APK 即可。

#### 5.2.3 正式签名配置（上架前必须做）

如果要把 App 发布到应用商店，需要生成自己的签名密钥，防止被篡改：

```powershell
# 1. 生成密钥库（只需执行一次）
keytool -genkey -v -keystore math_app.jks `
    -keyalg RSA -keysize 2048 -validity 10000 `
    -alias math_app -storepass changeit -keypass changeit
```

然后把 `math_app.jks` 放在 `android/app/` 下，并在 `android/app/build.gradle` 中配置签名（具体参考 Flutter 官方文档的 "Sign the app" 章节）。

### 5.3 iOS 打包

> ⚠️ **必须在 macOS 上操作**，且已安装 Xcode 并登录 Apple ID。

#### 5.3.1 预检

```bash
# 确保 CocoaPods 依赖安装
cd ios && pod install --repo-update && cd ..
```

#### 5.3.2 生成 Release 产物

```bash
flutter build ios --release
```

这条命令在 `ios/Runner/` 下生成已编译的二进制，但还不是 `.ipa` 文件。

#### 5.3.3 导出 .ipa（两种方式）

**方式 A：通过 Xcode 导出发布**

1. 用 Xcode 打开 `ios/Runner.xcworkspace`
2. 菜单栏：**Product → Archive**
3. Archive 完成后自动弹出 Organizer 窗口
4. 点 **Distribute App** → 选择分发方式：
   - **App Store Connect** → 上架 App Store
   - **TestFlight** → 内测分发
   - **Development** → 开发者设备直接安装

**方式 B：直接真机运行**

在 Xcode 顶部设备选择栏，选你的 iPhone / iPad，然后点 ▶ 运行即可。

#### 5.3.4 修改 Bundle Identifier

开发过程中如果 `com.zhiqing.math_app` 被占用，可以在 Xcode 修改：

1. 打开 `ios/Runner.xcworkspace`
2. 选中 `Runner` → `Signing & Capabilities`
3. 修改 `Bundle Identifier` 为唯一的，例如 `com.zhiqing.mathApp.daughter`

### 5.4 编译耗时参考

| 命令 | 首次（含下载依赖） | 后续（增量） |
|------|-----------------|------------|
| `flutter build apk` | 5-15 分钟 | 2-5 分钟 |
| `flutter build ios` | 10-20 分钟（含 CocoaPods） | 3-8 分钟 |
| `flutter pub get` | 2-5 分钟 | < 30 秒 |

### 5.5 产物体积分析

| 构建方式 | 产物大小 | 说明 |
|---------|---------|------|
| APK (release) | ~8-15 MB | 含所有架构（arm64-v8a, armeabi-v7a, x86_64） |
| APK (split per abi) | ~4-8 MB | 按架构分包，建议发给女儿用 arm64-v8a |
| AAB | ~6-12 MB | Google Play 自动拆包分发 |
| IPA | ~10-18 MB | 苹果分发格式 |

**安卓分包命令**（产物更小）：
```powershell
flutter build apk --release --target-platform android-arm64
# 仅 arm64-v8a 架构（覆盖 2020 年后所有主流手机），体积约 4-6 MB
```

---

## 第六章：发布与安装

### 6.1 安卓设备安装（详细指南见 `安装说明书.md`）

**最快路径**（给女儿用）：
1. 编译 APK：`flutter build apk --release`
2. 把 `app-release.apk` 通过微信文件传输助手发给女儿的安卓手机
3. 在手机上点击文件 → 安装
4. 如果提示「未知来源」→ 去设置里给微信授权安装权限

**更新内容**：修改网站 MD → 重新部署网站 → 女儿在 App 内下拉刷新就能看到，**不需要重新装 App**。

### 6.2 iPhone / iPad 安装

**免费方案（暑假首选，有 Mac）**：
1. 连数据线到 Mac，Xcode 打开 `ios/Runner.xcworkspace`
2. 顶部选设备 → ▶ 运行
3. 手机上首次打开提示「未受信任的开发者」
4. iPhone → 设置 → 通用 → VPN 与设备管理 → 信任你的 Apple ID
5. ✅ 有效期 7 天（免费签名限制），到期后重新用 Xcode 跑一次

**正式方案（上架 App Store）**：
1. 加入 Apple Developer Program（$99/年）
2. Xcode → Product → Archive → Distribute App → App Store Connect
3. 等 1-3 天审核，通过后女儿在 App Store 下载

### 6.3 跨设备使用

| 设备 | 安装方式 | 费用 |
|------|---------|------|
| 安卓手机 | APK 文件安装 | 免费永久 |
| 安卓平板 | APK 文件安装 | 免费永久 |
| iPhone（有 Mac） | Xcode 真机运行 | 免费 7 天循环 |
| iPhone（无 Mac） | TestFlight 或上架 | $99/年 |
| iPad（有 Mac） | Xcode 真机运行 | 免费 7 天循环 |
| iPad（无 Mac） | TestFlight 或上架 | $99/年 |

### 6.4 更新策略

```
网站内容更新 ─→ 重新部署服务器 ─→ App 内下拉刷新 ─→ 女儿看到新内容

App 功能更新 ─→ 修改 Dart 代码 ─→ 重新打包 ─→ 重新安装
```

> **核心原则**：内容更新不需要动 App，App 只更新「壳」的功能。这使得女儿能实时看到你修改后的知识点。

---

## 第七章：常见问题

### Q1：`flutter doctor` 显示 Android SDK 找不到
```powershell
[Environment]::SetEnvironmentVariable("ANDROID_HOME", "$env:LOCALAPPDATA\Android\Sdk", "User")
# 重开 PowerShell，再运行 flutter doctor
```

### Q2：`flutter build apk` 很慢 / 卡住
- 首次需要下载 Gradle 依赖（约 100MB），取决于网络
- 在国内可尝试设置 Gradle 镜像：在 `android/build.gradle` 中改为阿里云镜像
- 如果彻底卡死：关掉重试，`flutter clean` 清缓存后重试

### Q3：WebView 白屏
- 确认手机已联网（App 会显示离线提示页）
- 确认 URL 可访问：浏览器打开 `https://math.shanyiai.site` 是否正常
- 检查 `android/app/src/main/AndroidManifest.xml` 是否有 `<uses-permission android:name="android.permission.INTERNET" />`

### Q4：iOS 真机调试提示「签名失败」
- Xcode → Settings → Accounts → 确认 Apple ID 已添加
- `ios/Runner.xcworkspace` → Signing & Capabilities → Team 选你的 Apple ID
- Bundle Identifier 改成唯一的（例如 `com.yourname.math_app`）

### Q5：怎么改 App 图标
- 安卓：替换 `android/app/src/main/res/mipmap-*` 下的所有 `ic_launcher.png`（建议用 Android Studio 的 Image Asset 工具）
- iOS：替换 `ios/Runner/Assets.xcassets/AppIcon.appiconset` 下的所有图标

### Q6：怎么改 App 名字
- 安卓：修改 `android/app/src/main/AndroidManifest.xml` 中的 `android:label`
- iOS：Xcode 打开 `Runner` → Info → Bundle Name

### Q7：启动页背景色在夜间模式不一致？
`main.dart` 中 `ThemeProvider` 启动时先加载 `SharedPreferences` 再设置主题，这之间的短暂状态是 `ThemeMode.system`。如果设备本身是深色模式而你想强制浅色启动页，在 `ThemeProvider._load()` 中处理。

---

## 附录：命令速查表

```mermaid
flowchart TD
    A[拿到项目代码] --> B[.\setup.ps1]
    B --> C[生成平台文件 + 下载依赖]
    C --> D{开发阶段？}
    D -->|调试| E[flutter run]
    D -->|打包| F[flutter build apk --release]
    E --> G[连手机 / 开模拟器]
    G --> H[修改代码 → 热重载 ← 秒级见效!]
    F --> I[产物: app-release.apk]
    I --> J[发给女儿安装]
```

| 命令 | 用途 | 执行位置 |
|------|------|---------|
| `.\setup.ps1` | 首次初始化（Windows） | math-app/ |
| `./setup.sh` | 首次初始化（macOS/Linux） | math-app/ |
| `flutter run` | 调试运行（连真机或模拟器） | math-app/ |
| `flutter build apk --release` | 打包安卓 APK | math-app/ |
| `flutter build appbundle --release` | 打包安卓 AAB（上架） | math-app/ |
| `flutter build ios --release` | 打包 iOS | math-app/ |
| `flutter pub get` | 拉取/更新依赖 | math-app/ |
| `flutter clean` | 清缓存 | math-app/ |
| `flutter doctor` | 环境诊断 | 任意位置 |
| `flutter devices` | 列出可连接的设备 | math-app/ |

---

### 从零到启动 App 的终极流程（10 分钟版）

```
1. 确保 Flutter + Android Studio 已装     ← 你已完成
2. cd D:\Workspace\mine\数学\math-app
3. .\setup.ps1                            ← 生成工程 + 拉依赖
4. flutter build apk --release            ← 打包（3-5 分钟）
5. 拿到 build/app/outputs/flutter-apk/app-release.apk
6. 微信发给女儿 → 安装
```

> **如果只想快，现在你已经可以打包了。**
> **如果想精，从第三章「架构详解」开始读。**
