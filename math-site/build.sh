#!/bin/bash
# ============================================
# 数学知识库 · 构建脚本
# ============================================
# 用法:
#   ./build.sh              # 生成静态文件 + 构建 Docker 镜像
#   ./build.sh --no-docker  # 只生成静态文件，不构建镜像
#   ./build.sh --serve      # 生成后启动本地 HTTP 服务预览
# ============================================

set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
TAG="${1:-latest}"
NO_DOCKER=false
SERVE=false

for arg in "$@"; do
    case "$arg" in
        --no-docker) NO_DOCKER=true ;;
        --serve)     SERVE=true ;;
    esac
done

# ── 颜色 ──
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
info()  { echo -e "${GREEN}[OK]${NC} $1"; }
warn()  { echo -e "${YELLOW}[!!]${NC} $1"; }
error() { echo -e "${RED}[XX]${NC} $1"; }

cd "$DIR"

# ── 第1步：生成静态文件 ──
echo "═══ 生成静态文件 ═══"
if [ -f "generate_site.py" ]; then
    python generate_site.py
    if [ -d "output" ]; then
        page_count=$(find output -name "*.html" | wc -l)
        file_size=$(du -sh output | cut -f1)
        info "生成完成: $page_count 个页面, 共 $file_size"
    else
        error "output/ 目录不存在"
        exit 1
    fi
else
    error "generate_site.py 不存在"
    exit 1
fi

# ── 第2步：构建 Docker 镜像 ──
if [ "$NO_DOCKER" = false ]; then
    echo "═══ 构建 Docker 镜像 ═══"
    docker build -f Dockerfile.math \
        -t "zhiqing-math:$TAG" \
        -t "zhiqing-math:latest" \
        .
    info "Docker 镜像构建成功: zhiqing-math:$TAG"
fi

# ── 第3步：本地预览（可选） ──
if [ "$SERVE" = true ]; then
    echo "═══ 启动预览服务 ═══"
    echo "  访问: http://localhost:8082"
    if command -v npx &>/dev/null; then
        npx serve output -p 8082
    else
        python -m http.server 8082 -d output
    fi
fi

info "构建完成"
