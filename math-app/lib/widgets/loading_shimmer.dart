import 'package:flutter/material.dart';

/// 网页加载时的占位遮罩
///
/// 在 WebView 内容未就绪时覆盖一层品牌底色与旋转指示器，
/// 避免白屏，保持品牌一致性。
class LoadingShimmer extends StatelessWidget {
  const LoadingShimmer({super.key});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return Container(
      color: isDark ? const Color(0xFF121212) : Colors.white,
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const CircularProgressIndicator(color: Color(0xFF534AB7)),
            const SizedBox(height: 18),
            Text(
              '正在加载学习内容…',
              style: TextStyle(
                color: isDark ? Colors.white70 : Colors.black54,
                fontSize: 14,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
