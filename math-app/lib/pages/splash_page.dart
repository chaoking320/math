import 'dart:async';
import 'package:animate_do/animate_do.dart';
import 'package:flutter/material.dart';
import '../config/app_config.dart';
import 'home_page.dart';

/// 启动页（约 2.5 秒）
///
/// 背景品牌紫，中央 Logo 卡片弹性落下，四周漂浮的数学符号淡入，
/// 营造「眼前一亮」的第一印象，随后无缝过渡到主页。
class SplashPage extends StatefulWidget {
  const SplashPage({super.key});

  @override
  State<SplashPage> createState() => _SplashPageState();
}

class _SplashPageState extends State<SplashPage> {
  // 漂浮的数学符号及其位置（相对屏幕比例）
  final List<_Symbol> _symbols = const [
    _Symbol('π', 0.08, 0.15, 0),
    _Symbol('∑', 0.78, 0.12, 200),
    _Symbol('√', 0.18, 0.72, 400),
    _Symbol('∞', 0.82, 0.70, 100),
    _Symbol('θ', 0.50, 0.85, 500),
    _Symbol('∫', 0.30, 0.40, 300),
    _Symbol('α', 0.68, 0.45, 600),
  ];

  @override
  void initState() {
    super.initState();
    Timer(const Duration(milliseconds: 2500), () {
      if (mounted) {
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(builder: (_) => const HomePage()),
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bg = isDark ? const Color(0xFF1A1730) : const Color(0xFF534AB7);
    final size = MediaQuery.of(context).size;

    return Scaffold(
      backgroundColor: bg,
      body: Stack(
        children: [
          ..._symbols.map((s) => _floatingSymbol(s, size)),
          Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                FadeInDown(
                  duration: const Duration(milliseconds: 800),
                  child: Container(
                    width: 100,
                    height: 100,
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(26),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withOpacity(0.25),
                          blurRadius: 24,
                          offset: const Offset(0, 12),
                        ),
                      ],
                    ),
                    child: const Center(
                      child: Text(
                        '∑',
                        style: TextStyle(
                          fontSize: 56,
                          color: Color(0xFF534AB7),
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 26),
                FadeInUp(
                  duration: const Duration(milliseconds: 800),
                  child: const Text(
                    AppConfig.appName,
                    style: TextStyle(
                      fontSize: 34,
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 3,
                    ),
                  ),
                ),
                const SizedBox(height: 10),
                FadeInUp(
                  delay: const Duration(milliseconds: 250),
                  duration: const Duration(milliseconds: 800),
                  child: Text(
                    AppConfig.appTagline,
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.white.withOpacity(0.75),
                      letterSpacing: 1,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _floatingSymbol(_Symbol s, Size size) {
    return Positioned(
      left: size.width * s.left,
      top: size.height * s.top,
      child: FadeIn(
        delay: Duration(milliseconds: s.delay),
        duration: const Duration(milliseconds: 900),
        child: Text(
          s.text,
          style: TextStyle(
            fontSize: 38,
            color: Colors.white.withOpacity(0.13),
            fontWeight: FontWeight.bold,
          ),
        ),
      ),
    );
  }
}

class _Symbol {
  final String text;
  final double left;
  final double top;
  final int delay;

  const _Symbol(this.text, this.left, this.top, this.delay);
}
