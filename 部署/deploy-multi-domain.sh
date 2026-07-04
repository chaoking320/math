#!/bin/bash
# ================================================================
#  shanyiai.site 多域名 HTTPS 部署脚本
#  用法: bash deploy-multi-domain.sh
#  前提: 
#    1. 已 SSH 到服务器 150.158.43.55
#    2. DNSPod 已添加 A 记录（见 Step 1）
#    3. 已准备好 DNSPod API Token（ID + Key）
# ================================================================
set -euo pipefail

# ── 颜色 ──
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()  { echo -e "${GREEN}[OK]${NC}   $1"; }
warn()  { echo -e "${YELLOW}[!!]${NC}  $1"; }
error() { echo -e "${RED}[XX]${NC}  $1"; }
step()  { echo -e "\n${CYAN}═══ Step $1: $2 ═══${NC}"; }

# ── 全局变量 ──
DOMAIN="shanyiai.site"
SERVER_IP="150.158.43.55"
NGINX_SITES_DIR="/etc/nginx/conf.d/sites"
CERT_DIR="/etc/nginx/certs/${DOMAIN}"
OPT_MATH="/opt/math"
OPT_ZHIQING="/opt/zhiqing/aps"        # 实际项目目录（注意是 aps 子目录）
COMPOSE_FILE="${OPT_ZHIQING}/docker-compose.yml"
ORIGINAL_COMPOSE_BACKUP="${OPT_ZHIQING}/docker-compose.yml.bak.$(date +%Y%m%d)"

# ================================================================
#  Step 1: 确认环境 & 收集 DNSPod Token
# ================================================================
step "1/9" "确认环境 & 收集 DNSPod Token"

if [[ $(id -u) -ne 0 ]]; then
    error "请用 root 用户执行此脚本！"
    exit 1
fi

echo ""
warn "请输入 DNSPod API 密钥（在 dnspod.cn → 控制台 → 我的账号 → API 密钥 创建）"
read -rp "  DNSPod ID : " DP_ID
read -rp "  DNSPod Key: " DP_KEY

if [[ -z "$DP_ID" || -z "$DP_KEY" ]]; then
    error "DNSPod ID 和 Key 不能为空！"
    exit 1
fi

info "DNSPod Token 已记录"

echo ""
warn "请先确认已在 DNSPod 添加以下 A 记录指向 ${SERVER_IP}:"
echo "    @        → ${SERVER_IP}  (主站)"
echo "    math     → ${SERVER_IP}  (数学站)"
echo "    manage   → ${SERVER_IP}  (智擎后台)"
echo "    api      → ${SERVER_IP}  (智擎API)"
echo ""
read -rp "  已添加？(y/n): " dns_ok
if [[ "$dns_ok" != "y" ]]; then
    error "请先去 DNSPod 添加 A 记录后再运行此脚本！"
    exit 1
fi

# ================================================================
#  Step 2: 安装 acme.sh 并申请泛域名证书
# ================================================================
step "2/9" "安装 acme.sh 并申请泛域名 SSL 证书"

if command -v /opt/acme.sh/acme.sh &>/dev/null; then
    info "acme.sh 已存在，跳过安装"
else
    git clone https://github.com/acmesh-official/acme.sh.git /opt/acme.sh --depth 1
    cd /opt/acme.sh && ./acme.sh --install --home /opt/acme.sh
    info "acme.sh 安装完成"
fi

# 确保证书目标目录存在（acme.sh --issue 安装证书时需要）
mkdir -p "${CERT_DIR}"

# 强制使用 Let's Encrypt（避免 acme.sh 3.x 默认 ZeroSSL 要求邮箱注册）
/opt/acme.sh/acme.sh --set-default-ca --server letsencrypt

# 申请泛域名证书（DNS-01 通过 DNSPod API）
export DP_Id="$DP_ID"
export DP_Key="$DP_KEY"

# 验证 DNSPod API Token 是否可用
if ! curl -s -X POST https://dnsapi.cn/Domain.List \
    -d "login_token=${DP_Id},${DP_Key}&format=json" | grep -q '"code":"1"'; then
    error "DNSPod API Token 验证失败，请检查 DNSPod ID 和 Key 是否正确"
    exit 1
fi
info "DNSPod API Token 验证通过"

# 申请泛域名证书（DNS-01 通过 DNSPod API）
# 注意：acme.sh 在证书已有效且未到期时会返回 exit code 2（Skipping），需要单独处理
set +e
/opt/acme.sh/acme.sh --issue \
    --server letsencrypt \
    --dns dns_dp \
    -d "${DOMAIN}" \
    -d "*.${DOMAIN}" \
    --key-file "${CERT_DIR}/${DOMAIN}.key" \
    --fullchain-file "${CERT_DIR}/fullchain.cer" \
    --reloadcmd "nginx -s reload 2>/dev/null || true"
issue_rc=$?
set -e

if [[ "$issue_rc" -eq 2 ]]; then
    info "证书已存在且未到期，直接安装到 Nginx 目标目录..."
    /opt/acme.sh/acme.sh --install-cert \
        -d "${DOMAIN}" \
        --key-file "${CERT_DIR}/${DOMAIN}.key" \
        --fullchain-file "${CERT_DIR}/fullchain.cer" \
        --reloadcmd "nginx -s reload 2>/dev/null || true"
elif [[ "$issue_rc" -ne 0 ]]; then
    error "证书申请失败（exit code: $issue_rc）"
    exit 1
fi

# 安装自动续约 cron（acme.sh 默认会装，这里确保一下）
/opt/acme.sh/acme.sh --install-cronjob

info "SSL 泛域名证书申请成功！路径: ${CERT_DIR}/"
ls -la "${CERT_DIR}/"

# ================================================================
#  Step 3: 安装宿主 Nginx
# ================================================================
step "3/9" "安装宿主 Nginx"

if command -v nginx &>/dev/null; then
    warn "Nginx 已存在，将覆盖配置"
else
    # OpenCloudOS / CentOS / RHEL 系用 yum
    if command -v yum &>/dev/null; then
        yum install -y nginx
    elif command -v apt-get &>/dev/null; then
        apt-get update && apt-get install -y nginx
    else
        error "无法识别包管理器，请手动安装 Nginx"
        exit 1
    fi
    info "Nginx 安装完成"
fi

# 创建目录
mkdir -p "${NGINX_SITES_DIR}" "${CERT_DIR}" "/var/www/${DOMAIN}"

# 备份原配置
[[ -f /etc/nginx/nginx.conf ]] && cp /etc/nginx/nginx.conf /etc/nginx/nginx.conf.bak.$(date +%Y%m%d)

info "Nginx 目录结构就绪"

# ================================================================
#  Step 4: 写入 Nginx 主配置
# ================================================================
step "4/9" "写入 Nginx 主配置"

cat > /etc/nginx/nginx.conf << 'NGINX_CONF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log;
pid /run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for" '
                    'rt=$request_time';

    access_log /var/log/nginx/access.log main;

    sendfile        on;
    tcp_nopush      on;
    keepalive_timeout   65;
    types_hash_max_size 2048;

    # 关闭版本号泄露
    server_tokens off;

    # Gzip 全局压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml image/svg+xml;
    gzip_min_length 1000;

    # 加载所有站点配置
    include /etc/nginx/conf.d/sites/*.conf;
}
NGINX_CONF

info "nginx.conf 已写入"

# ================================================================
#  Step 5: 写入多站点配置文件（4个）
# ================================================================
step "5/9" "写入多站点 Nginx 配置（4个域名）"

# --- 5a. HTTP → HTTPS 全局跳转 ---
cat > "${NGINX_SITES_DIR}/00-ssl-redirect.conf" << EOF
# HTTP → HTTPS 全局跳转
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name ${DOMAIN} math.${DOMAIN} manage.${DOMAIN} api.${DOMAIN} *.${DOMAIN};

    # acme.sh HTTP-01 验证（备用）
    location /.well-known/acme-challenge/ {
        root /usr/share/nginx/html;
        allow all;
    }

    # 其余全部跳转 HTTPS
    location / {
        return 301 https://\$host\$request_uri;
    }
}
EOF
info "  [1/4] 00-ssl-redirect.conf ✓"

# --- 5b. 数学站 math.shanyiai.site ---
cat > "${NGINX_SITES_DIR}/20-math-${DOMAIN}.conf" << EOF
# 数学知识库站点
server {
    listen 443 ssl http2;
    server_name math.${DOMAIN};

    ssl_certificate     ${CERT_DIR}/fullchain.cer;
    ssl_certificate_key ${CERT_DIR}/${DOMAIN}.key;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    location / {
        proxy_pass http://127.0.0.1:8081;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
}
EOF
info "  [2/4] 20-math-${DOMAIN}.conf ✓"

# --- 5c. 智擎后台 manage.shanyiai.site ---
cat > "${NGINX_SITES_DIR}/30-manage-${DOMAIN}.conf" << EOF
# 智擎管理后台（前端SPA + API代理）
server {
    listen 443 ssl http2;
    server_name manage.${DOMAIN};

    ssl_certificate     ${CERT_DIR}/fullchain.cer;
    ssl_certificate_key ${CERT_DIR}/${DOMAIN}.key;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # 前端 SPA → app 容器内嵌 Nginx (:8082)
    location / {
        proxy_pass http://127.0.0.1:8082;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 120s;
    }

    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
}
EOF
info "  [3/4] 30-manage-${DOMAIN}.conf ✓"

# --- 5d. 智擎纯API api.shanyiai.site ---
cat > "${NGINX_SITES_DIR}/40-api-${DOMAIN}.conf" << EOF
# 智擎 API 服务（仅 API，无前端）
server {
    listen 443 ssl http2;
    server_name api.${DOMAIN};

    ssl_certificate     ${CERT_DIR}/fullchain.cer;
    ssl_certificate_key ${CERT_DIR}/${DOMAIN}.key;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    location = / {
        default_type application/json;
        return 200 '{"service":"zhiqing-api","version":"1.0"}';
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8083/api/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 120s;
        client_max_body_size 50m;

        add_header Access-Control-Allow-Origin "https://manage.${DOMAIN}" always;
        add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS, PATCH" always;
        add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;

        if (\$request_method = OPTIONS) {
            add_header Access-Control-Allow-Origin "https://manage.${DOMAIN}" always;
            add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS, PATCH" always;
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
            add_header Access-Control-Max-Age 1728000;
            add_header Content-Length 0;
            add_header Content-Type text/plain;
            return 204;
        }
    }

    location / {
        default_type application/json;
        return 404 '{"error":"not found"}';
    }

    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
}
EOF
info "  [4/4] 40-api-${DOMAIN}.conf ✓"

# ================================================================
#  Step 6: 处理 docker-compose.yml — 检测 multi-domain 文件 + 端口改造
# ================================================================
step "6/9" "处理 docker-compose.yml — 自动识别新文件 + 端口收归 + 内存限制"

# ── 检查是否有 docker-compose.multi-domain.yml（用户拖上来的）──
MULTI_FILE="${OPT_ZHIQING}/docker-compose.multi-domain.yml"
NEW_FILE_COPIED=false

if [[ -f "$MULTI_FILE" ]]; then
    warn "检测到 docker-compose.multi-domain.yml！自动覆盖旧文件..."
    
    # 备份原始文件
    cp "${COMPOSE_FILE}" "${COMPOSE_FILE}.bak.$(date +%Y%m%d%H%M)" 2>/dev/null || true
    
    # 覆盖为新文件
    cp "$MULTI_FILE" "${COMPOSE_FILE}"
    info "已覆盖为新文件！包含：端口127.0.0.1 + 内存限制 + 数学站服务"
    NEW_FILE_COPIED=true
else
    if [[ ! -f "${COMPOSE_FILE}" ]]; then
        error "找不到 docker-compose.yml: ${COMPOSE_FILE}"
        exit 1
    fi
    warn "未检测到 multi-domain 文件，使用现有 docker-compose.yml 进行修改..."
    cp "${COMPOSE_FILE}" "${COMPOSE_FILE}.bak.$(date +%Y%m%d%H%M)"
fi

# ── 如果没使用新文件，用 sed 改造现有文件 ──
if [[ "$NEW_FILE_COPIED" == "false" ]]; then
    warn "正在修改 ${COMPOSE_FILE}（端口收归 127.0.0.1）..."

    # MySQL
    sed -i 's|- "\${MYSQL_PORT:-3306}:3306"|- "127.0.0.1:\${MYSQL_PORT:-3306}:3306"|' "${COMPOSE_FILE}"
    # Redis
    sed -i 's|- "\${REDIS_PORT:-6379}:6379"|- "127.0.0.1:\${REDIS_PORT:-6379}:6379"|' "${COMPOSE_FILE}"
    # RabbitMQ AMQP
    sed -i 's|- "\${RABBITMQ_AMQP_PORT:-5672}:5672"|- "127.0.0.1:\${RABBITMQ_AMQP_PORT:-5672}:5672"|' "${COMPOSE_FILE}"
    # RabbitMQ Management
    sed -i 's|- "\${RABBITMQ_MANAGEMENT_PORT:-15672}:15672"|- "127.0.0.1:\${RABBITMQ_MANAGEMENT_PORT:-15672}:15672"|' "${COMPOSE_FILE}"
    # MinIO API
    sed -i 's|- "\${MINIO_API_PORT:-9000}:9000"|- "127.0.0.1:\${MINIO_API_PORT:-9000}:9000"|' "${COMPOSE_FILE}"
    # MinIO Console
    sed -i 's|- "\${MINIO_CONSOLE_PORT:-9001}:9001"|- "127.0.0.1:\${MINIO_CONSOLE_PORT:-9001}:9001"|' "${COMPOSE_FILE}"
    # App 端口拆分
    sed -i 's|- "\${APP_PORT:-80}:80"|- "127.0.0.1:8082:80"\n      - "127.0.0.1:8083:8080"|' "${COMPOSE_FILE}"

    # 在文件末尾追加数学站服务
    cat >> "${COMPOSE_FILE}" << 'MATH_SERVICE'

  # ── 数学知识库站点 ─────────────────────
  math-site:
    image: zhiqing-math:latest
    build:
      context: /opt/math
      dockerfile: Dockerfile.math
    container_name: zhiqing-math
    restart: unless-stopped
    networks:
      - zhiqing-net
    ports:
      - "127.0.0.1:8081:80"
    volumes:
      - /opt/math/output:/usr/share/nginx/html
    deploy:
      resources:
        limits:
          memory: 64m
    healthcheck:
      test: ["CMD", "nginx", "-t"]
      interval: 30s
      timeout: 5s
      retries: 3
MATH_SERVICE

    info "端口修改 + 数学站追加完成"
fi

info "验证 docker-compose.yml 变更:"
grep -E "^(  [a-z]|.*127\.0\.0\.1)" "${COMPOSE_FILE}" 2>/dev/null | grep -v "^#" | head -20

# ================================================================
#  Step 7: 构建并启动数学站 Docker 容器
# ================================================================
step "7/9" "构建数学站 Docker 镜像并启动"

cd "${OPT_MATH}"

# 检查是否有 Dockerfile.math
if [[ ! -f "${OPT_MATH}/Dockerfile.math" ]]; then
    warn "未找到 Dockerfile.math，尝试创建..."
    
    # 创建 Dockerfile.math
    cat > "${OPT_MATH}/Dockerfile.math" << 'DFMATH'
FROM nginx:alpine
COPY output /usr/share/nginx/html

RUN cat > /etc/nginx/conf.d/default.conf << 'NGINX_CONF'
server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;
    charset utf-8;
    gzip on;
    gzip_types text/html text/css text/plain application/javascript application/json image/svg+xml;
    gzip_min_length 1024;
    location / { try_files $uri $uri/ /index.html; }
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot) { expires 30d; add_header Cache-Control "public, immutable"; }
}
NGINX_CONF

EXPOSE 80
DFMATH
    info "Dockerfile.math 已创建"
fi

# 检查 Python 是否可用，生成静态文件
if command -v python3 &>/dev/null; then
    if [[ -f generate_site.py ]]; then
        warn "正在生成静态网站文件..."
        pip3 install --break-system-packages markdown jinja2 beautifulsoup4 2>/dev/null || true
        python3 generate_site.py
        info "静态文件生成完成"
    else
        warn "generate_site.py 不存在，跳过静态生成（使用已有 output/）"
    fi
else
    warn "Python3 不可用，跳过静态生成"
fi

# 检查 output 目录
if [[ -d "${OPT_MATH}/output" ]]; then
    page_count=$(find "${OPT_MATH}/output" -name "*.html" 2>/dev/null | wc -l)
    info "发现 ${page_count} 个 HTML 页面"
else
    error "output/ 目录不存在！请先运行 python generate_site.py"
    exit 1
fi

# 构建 Docker 镜像
warn "正在构建 zhiqing-math Docker 镜像..."
docker build -f "${OPT_MATH}/Dockerfile.math" \
    -t zhiqing-math:latest \
    -t zhiqing-math:$(date +%Y%m%d) \
    "${OPT_MATH}"

info "数学站镜像构建完成"

# ================================================================
#  Step 8: 重启所有 Docker 服务
# ================================================================
step "8/9" "重启全部 Docker 服务（应用新端口配置）"

cd "${OPT_ZHIQING}"

warn "停止现有容器..."
docker compose down

warn "启动容器（含端口变更 + 新增数学站）..."
docker compose up -d

# 等待服务就绪
sleep 10

info "检查容器状态:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep -E "(zhiqing|NAME)"

# ================================================================
#  Step 9: 启动 Nginx 并验证
# ================================================================
step "9/9" "启动 Nginx + 最终验证"

# 测试 Nginx 配置
nginx -t
if [[ $? -ne 0 ]]; then
    error "Nginx 配置有误！请检查上述输出"
    exit 1
fi

# 启动 Nginx
systemctl enable nginx
systemctl restart nginx

info "Nginx 已启动"

# 本地验证各站点
echo ""
warn "===== 本地验证 ====="

for domain in "math.${DOMAIN}" "manage.${DOMAIN}" "api.${DOMAIN}"; do
    status=$(curl -sk -o /dev/null -w "%{http_code}" "https://${domain}" 2>/dev/null || echo "000")
    if [[ "$status" == "000" ]]; then
        error "  ${domain} → 无法连接（DNS 可能还没生效或 Nginx 未监听）"
    elif [[ "$status" == "301" || "$status" == "302" ]]; then
        warn "  ${domain} → HTTP ${status}（重定向正常）"
    elif [[ "$status" == "200" || "$status" == "404" ]]; then
        info "  ${domain} → HTTP ${status} ✓"
    else
        warn "  ${domain} → HTTP ${status}"
    fi
done

echo ""
echo "============================================================="
echo -e "${GREEN}  🎉 部署完成！${NC}"
echo "============================================================="
echo ""
echo "请在浏览器中访问以下地址进行最终验证："
echo "  🔗 https://math.${DOMAIN}       （数学知识库）"
echo "  🔗 https://manage.${DOMAIN}     （智擎管理后台）"
echo "  🔗 https://api.${DOMAIN}        （智擎 API）"
echo "  🔗 https://${DOMAIN}            （主站，待建导航页）"
echo ""
echo "如果某个域名打不开："
echo "  1. 检查 DNS 解析是否生效: dig <域名>"
echo "  2. 检查对应容器是否运行: docker ps"
echo "  3. 查看 Nginx 日志: tail -f /var/log/nginx/error.log"
echo ""
echo "常用运维命令："
echo "  重启 Nginx:  systemctl restart nginx"
echo "  重启全部:    cd ${OPT_ZHIQING} && docker compose restart"
echo "  只重启数学站: docker restart zhiqing-math"
echo "  查看日志:    docker logs -f zhiqing-app"
echo "============================================================="
