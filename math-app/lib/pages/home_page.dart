import 'dart:async';
import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:webview_flutter/webview_flutter.dart';
import '../config/app_config.dart';
import '../data/grade_nav.dart';
import '../providers/theme_provider.dart';
import '../widgets/loading_shimmer.dart';
import '../widgets/offline_view.dart';

/// 主页：WebView 壳
///
/// 全屏加载线上数学网站，保留网站已有的 KaTeX 公式渲染、
/// 暗黑/亮色切换、练习题折叠等全部能力。App 层叠加：
///   - 渐变 AppBar + 加载进度条
///   - 抽屉式学段导航（直达各年级）
///   - 主题切换（同步原生 UI）
///   - 离线检测提示
///   - 下拉刷新
class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  late final WebViewController _controller;
  int _progress = 0;
  bool _isLoading = true;
  bool _isOffline = false;
  String _title = AppConfig.appName;
  StreamSubscription? _connSub;

  @override
  void initState() {
    super.initState();
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setNavigationDelegate(
        NavigationDelegate(
          onProgress: (progress) => setState(() => _progress = progress),
          onPageStarted: (_) => setState(() => _isLoading = true),
          onPageFinished: (_) async {
            setState(() => _isLoading = false);
            final t = await _controller.getTitle();
            if (t != null && t.isNotEmpty && mounted) {
              setState(() => _title = t);
            }
          },
          onWebResourceError: (_) {},
        ),
      )
      ..loadRequest(Uri.parse(AppConfig.homeUrl));

    _initConnectivity();
  }

  Future<void> _initConnectivity() async {
    final results = await Connectivity().checkConnectivity();
    _updateOffline(results);
    _connSub = Connectivity().onConnectivityChanged.listen(_updateOffline);
  }

  void _updateOffline(List<ConnectivityResult> results) {
    if (!mounted) return;
    final offline =
        results.contains(ConnectivityResult.none) || results.isEmpty;
    setState(() => _isOffline = offline);
  }

  void _openUrl(String url) {
    _controller.loadRequest(Uri.parse(url));
  }

  @override
  void dispose() {
    _connSub?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: _buildAppBar(),
      drawer: _buildDrawer(),
      body: _isOffline
          ? OfflineView(
              onRetry: () async {
                final r = await Connectivity().checkConnectivity();
                _updateOffline(r);
                if (!_isOffline) _controller.reload();
              },
            )
          : RefreshIndicator(
              onRefresh: () => _controller.reload(),
              child: Stack(
                children: [
                  WebViewWidget(controller: _controller),
                  if (_isLoading) const LoadingShimmer(),
                ],
              ),
            ),
      floatingActionButton: _isOffline
          ? null
          : FloatingActionButton(
              onPressed: () => _openUrl(AppConfig.homeUrl),
              backgroundColor: const Color(0xFF534AB7),
              foregroundColor: Colors.white,
              tooltip: '回到首页',
              child: const Icon(Icons.home),
            ),
    );
  }

  PreferredSizeWidget _buildAppBar() {
    return AppBar(
      flexibleSpace: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            colors: [Color(0xFF534AB7), Color(0xFF7F77DD)],
          ),
        ),
      ),
      leading: Builder(
        builder: (ctx) => IconButton(
          icon: const Icon(Icons.menu, color: Colors.white),
          onPressed: () => Scaffold.of(ctx).openDrawer(),
        ),
      ),
      title: Text(
        _title,
        style: const TextStyle(
          color: Colors.white,
          fontWeight: FontWeight.w600,
          fontSize: 17,
        ),
        overflow: TextOverflow.ellipsis,
      ),
      actions: [
        IconButton(
          icon: const Icon(Icons.refresh, color: Colors.white),
          onPressed: () => _controller.reload(),
        ),
        Consumer<ThemeProvider>(
          builder: (_, tp, __) => IconButton(
            icon: Icon(
              tp.mode == ThemeMode.dark
                  ? Icons.light_mode
                  : Icons.dark_mode,
              color: Colors.white,
            ),
            onPressed: () => tp.toggle(),
          ),
        ),
      ],
      bottom: PreferredSize(
        preferredSize: const Size.fromHeight(3),
        child: _progress < 100
            ? LinearProgressIndicator(
                value: _progress / 100.0,
                backgroundColor: Colors.white24,
                valueColor:
                    const AlwaysStoppedAnimation<Color>(Colors.white),
              )
            : const SizedBox.shrink(),
      ),
    );
  }

  Widget _buildDrawer() {
    return Drawer(
      child: Column(
        children: [
          Container(
            width: double.infinity,
            padding: const EdgeInsets.fromLTRB(20, 52, 20, 20),
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                colors: [Color(0xFF534AB7), Color(0xFF7F77DD)],
              ),
            ),
            child: const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '智擎数学',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 22,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                SizedBox(height: 6),
                Text(
                  '选择学段，开始学习',
                  style: TextStyle(color: Colors.white70, fontSize: 13),
                ),
              ],
            ),
          ),
          Expanded(
            child: ListView(
              padding: EdgeInsets.zero,
              children: [
                ListTile(
                  leading: const Icon(Icons.home_outlined,
                      color: Color(0xFF534AB7)),
                  title: const Text('首页'),
                  onTap: () {
                    Navigator.pop(context);
                    _openUrl(AppConfig.homeUrl);
                  },
                ),
                const Divider(height: 1),
                ...gradeNav.expand((section) => [
                  Padding(
                    padding:
                        const EdgeInsets.fromLTRB(16, 14, 16, 4),
                    child: Text(
                      section.title,
                      style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFF534AB7),
                        letterSpacing: 0.5,
                      ),
                    ),
                  ),
                  ...section.items.map(
                    (item) => ListTile(
                      dense: true,
                      title: Text(item.title),
                      trailing: const Icon(Icons.chevron_right,
                          size: 18, color: Colors.grey),
                      onTap: () {
                        Navigator.pop(context);
                        _openUrl(
                            '${AppConfig.siteBaseUrl}${item.path}');
                      },
                    ),
                  ),
                ]),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
