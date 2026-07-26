# 修复 Gradle 下载超时问题（国内网络）

Write-Host "=== Gradle 下载修复 ===" -ForegroundColor Cyan

# 1. 配置 ANDROID_HOME
$sdkPath = "$env:LOCALAPPDATA\Android\Sdk"
if (Test-Path $sdkPath) {
    [Environment]::SetEnvironmentVariable("ANDROID_HOME", $sdkPath, "User")
    Write-Host "[OK] ANDROID_HOME = $sdkPath" -ForegroundColor Green
} else {
    Write-Host "[WARN] SDK 路径不存在: $sdkPath" -ForegroundColor Yellow
}

# 2. 先杀掉可能锁着 Gradle 缓存的 Java 进程
Get-Process "java" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1

# 3. 改 gradle-wrapper.properties 为腾讯云镜像
$wrapperFile = "android\gradle\wrapper\gradle-wrapper.properties"
$mirrorUrl = "https://mirrors.cloud.tencent.com/gradle/gradle-9.1.0-all.zip"

$content = Get-Content $wrapperFile -Raw
$oldUrl = "https\://services.gradle.org/distributions/gradle-9.1.0-all.zip"
$newUrl = "https\://mirrors.cloud.tencent.com/gradle/gradle-9.1.0-all.zip"
$content = $content.Replace($oldUrl, $newUrl)
Set-Content -Path $wrapperFile -Value $content -NoNewline -Force
Write-Host "[OK] gradle-wrapper.properties 已改为镜像源" -ForegroundColor Green

# 4. 手动下载 Gradle zip 到缓存目录
$gradleVer = "gradle-9.1.0-all"
$cacheDir = "$env:USERPROFILE\.gradle\wrapper\dists\$gradleVer\7wzd0jkjit61aq2p43wpjgij9"
$zipPath = "$cacheDir\$gradleVer.zip"

if (Test-Path $zipPath) {
    Write-Host "[OK] Gradle zip 已存在，跳过下载。" -ForegroundColor Green
} else {
    Write-Host "[1/2] 下载 Gradle 9.1.0（约 120MB，腾讯云镜像）..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path $cacheDir | Out-Null
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $mirrorUrl -OutFile "$zipPath.tmp" -UseBasicParsing
        Rename-Item "$zipPath.tmp" $zipPath -Force
        Write-Host "[OK] 下载完成" -ForegroundColor Green
    } catch {
        Write-Host "[ERROR] 下载失败，请手动下载：" -ForegroundColor Red
        Write-Host "  打开: https://mirrors.cloud.tencent.com/gradle/gradle-9.1.0-all.zip"
        Write-Host "  放到: $zipPath"
        exit 1
    }
}

Write-Host ""
Write-Host "=== 完成 ===" -ForegroundColor Green
Write-Host "重开 PowerShell，运行："
Write-Host "  cd D:\Workspace\mine\数学\math-app"
Write-Host "  flutter build apk --release"
Write-Host ""
