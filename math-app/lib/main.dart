import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'config/app_config.dart';
import 'pages/splash_page.dart';
import 'providers/theme_provider.dart';
import 'theme/app_theme.dart';

/// 应用入口
///
/// 通过 Provider 注入主题状态，根据主题模式切换浅色/深色，
/// 首屏展示启动页，随后进入主页。
void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => ThemeProvider(),
      child: Consumer<ThemeProvider>(
        builder: (context, theme, _) {
          return MaterialApp(
            title: AppConfig.appName,
            debugShowCheckedModeBanner: false,
            theme: AppTheme.light(),
            darkTheme: AppTheme.dark(),
            themeMode: theme.mode,
            home: const SplashPage(),
          );
        },
      ),
    );
  }
}
