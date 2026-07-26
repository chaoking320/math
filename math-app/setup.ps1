# Flutter Math App Setup Script (Windows)
# Run in PowerShell: .\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== ZhiQing Math App Init ===" -ForegroundColor Cyan

# 1. Check Flutter
try {
    flutter --version | Out-Null
} catch {
    Write-Host "[ERROR] Flutter not found. Install: https://docs.flutter.dev/get-started/install" -ForegroundColor Red
    exit 1
}

# 2. Create platform dirs if missing
if (-not (Test-Path "android") -or -not (Test-Path "ios")) {
    Write-Host "[1/2] Creating android/ios project dirs..." -ForegroundColor Yellow
    flutter create --platforms=android,ios --org com.zhiqing --project-name math_app .
} else {
    Write-Host "[1/2] Platform dirs already exist, skipping." -ForegroundColor Green
}

# 3. Get dependencies
Write-Host "[2/2] Getting packages..." -ForegroundColor Yellow
flutter pub get

Write-Host ""
Write-Host "=== Done ===" -ForegroundColor Green
Write-Host "Next steps:"
Write-Host "  Debug run : flutter run"
Write-Host "  Build APK : flutter build apk --release"
Write-Host "  Build iOS : flutter build ios --release (needs macOS + Xcode)"
Write-Host ""
