import 'package:flutter/material.dart';

/// 统一视觉主题
///
/// 采用 Material 3 设计语言，主色取自品牌紫 (#534AB7)。
/// AppBar、抽屉头部、进度条、按钮均围绕这一主色构建，
/// 与线上网站「暗黑宇宙主题」形成连贯的品牌感。
class AppTheme {
  static const Color primary = Color(0xFF534AB7);
  static const Color primaryLight = Color(0xFF7F77DD);
  static const Color accent = Color(0xFF1D9E75);

  static ThemeData light() => ThemeData(
        useMaterial3: true,
        brightness: Brightness.light,
        colorScheme: ColorScheme.fromSeed(
          seedColor: primary,
          brightness: Brightness.light,
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: primary,
          foregroundColor: Colors.white,
          elevation: 0,
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: primary,
            foregroundColor: Colors.white,
          ),
        ),
      );

  static ThemeData dark() => ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        colorScheme: ColorScheme.fromSeed(
          seedColor: primary,
          brightness: Brightness.dark,
        ),
        appBarTheme: AppBarTheme(
          backgroundColor: Colors.grey[900],
          foregroundColor: Colors.white,
          elevation: 0,
        ),
      );
}
