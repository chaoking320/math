#!/usr/bin/env bash
# 一键初始化 Flutter 项目（macOS / Linux）
# 作用：生成安卓/iOS 平台工程目录并拉取依赖
# 用法：chmod +x setup.sh && ./setup.sh

set -e

echo -e "\033[36m=== 智擎数学 App 初始化 ===\033[0m"

# 1. 检查 Flutter
if ! command -v flutter &> /dev/null; then
  echo -e "\033[31m[错误] 未检测到 Flutter，请先安装：https://docs.flutter.dev/get-started/install\033[0m"
  exit 1
fi

# 2. 生成平台目录
if [ ! -d "android" ] || [ ! -d "ios" ]; then
  echo -e "\033[33m[1/2] 生成安卓/iOS 工程目录...\033[0m"
  flutter create --platforms=android,ios --org com.zhiqing --project-name math_app .
else
  echo -e "\033[32m[1/2] 平台目录已存在，跳过生成。\033[0m"
fi

# 3. 拉取依赖
echo -e "\033[33m[2/2] 拉取依赖包...\033[0m"
flutter pub get

echo ""
echo -e "\033[32m=== 初始化完成 ===\033[0m"
echo "下一步："
echo "  调试运行 : flutter run"
echo "  打包安卓 : flutter build apk --release"
echo "  打包苹果 : flutter build ios --release  (需 macOS + Xcode)"
echo ""
