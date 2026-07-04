# shanyiai.site 多域名部署 · 手动操作速查表
#
# 使用方式: SSH 到 150.158.43.55 后，按顺序复制命令执行
# 预计总耗时: 60-90 分钟（大部分是等待 Docker build）
#
# ════════════════════════════════════════════════
#  Step 1: DNS 解析（在 DNSPod 网页上操作，不需要 SSH）
# ════════════════════════════════════════════════

# 打开 https://console.dnspod.cn/dns/list/shanyiai.site
# 添加以下 A 记录 → 全部指向 150.158.43.55：
#   主机记录   类型   记录值
#   @          A      150.158.43.55
#   math       A      150.158.43.55
#   manage     A      150.158.43.55
#   api        A      150.158.43.55


# ════════════════════════════════════════════════
#  Step 2: SSL 泛域名证书（SSH 执行）
# ════════════════════════════════════════════════

# 2.1 安装 acme.sh
git clone https://github.com/acmesh-official/acme.sh.git /opt/acme.sh --depth 1
cd /opt/acme.sh && ./acme.sh --install --home /opt/acme.sh

# 2.2 设置 DNSPod Token（先去 dnspod.cn 控制台创建 API 密钥）
export DP_Id="你的ID"
export DP_Key="你的Key"

# 2.3 申请泛域名证书
mkdir -p /etc/nginx/certs/shanyiai.site
/opt/acme.sh/acme.sh --issue \
  --dns dns_dp \
  -d '*.shanyiai.site' \
  -d 'shanyiai.site' \
  --key-file /etc/nginx/certs/shanyiai.site/shanyiai.site.key \
  --fullchain-file /etc/nginx/certs/shanyiai.site/fullchain.cer \
  --reloadcmd "nginx -s reload"

# 2.4 安装自动续约 cron
/opt/acme.sh/acme.sh --install-cronjob


# ════════════════════════════════════════════════
#  Step 3: 安装 Nginx
# ════════════════════════════════════════════════

yum install -y nginx
mkdir -p /etc/nginx/conf.d/sites /var/www/shanyiai.site


# ════════════════════════════════════════════════
#  Step 4: 写入配置文件（4 个文件）
# ════════════════════════════════════════════════

# 4.0 主 nginx.conf
cp /etc/nginx/nginx.conf /etc/nginx/nginx.conf.bak
cat > /etc/nginx/nginx.conf << 'EOF'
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
                    '"$http_user_agent" "$http_x_forwarded_for"';
    access_log /var/log/nginx/access.log main;
    sendfile        on; tcp_nopush on; keepalive_timeout   65;
    server_tokens off;
    gzip on; gzip_types text/plain text/css application/json application/javascript text/xml image/svg+xml;
    include /etc/nginx/conf.d/sites/*.conf;
}
EOF

# 4.1 HTTP→HTTPS 跳转
cat > /etc/nginx/conf.d/sites/00-ssl-redirect.conf << 'EOF'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name shanyiai.site math.shanyiai.site manage.shanyiai.site api.shanyiai.site *.shanyiai.site;
    location /.well-known/acme-challenge/ { root /usr/share/nginx/html; allow all; }
    location / { return 301 https://$host$request_uri; }
}
EOF

# 4.2 数学站
cat > /etc/nginx/conf.d/sites/20-math.shanyiai.site.conf << 'EOF'
server {
    listen 443 ssl http2; server_name math.shanyiai.site;
    ssl_certificate /etc/nginx/certs/shanyiai.site/fullchain.cer;
    ssl_certificate_key /etc/nginx/certs/shanyiai.site/shanyiai.site.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on; ssl_session_cache shared:SSL:10m; ssl_session_timeout 10m;
    location / {
        proxy_pass http://127.0.0.1:8081;
        proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# 4.3 智擎后台
cat > /etc/nginx/conf.d/sites/30-manage.shanyiai.site.conf << 'EOF'
server {
    listen 443 ssl http2; server_name manage.shanyiai.site;
    ssl_certificate /etc/nginx/certs/shanyiai.site/fullchain.cer;
    ssl_certificate_key /etc/nginx/certs/shanyiai.site/shanyiai.site.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on; ssl_session_cache shared:SSL:10m; ssl_session_timeout 10m;
    location / {
        proxy_pass http://127.0.0.1:8082;
        proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1; proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";
        proxy_read_timeout 120s;
    }
}
EOF

# 4.4 智擎 API
cat > /etc/nginx/conf.d/sites/40-api.shanyiai.site.conf << 'EOF'
server {
    listen 443 ssl http2; server_name api.shanyiai.site;
    ssl_certificate /etc/nginx/certs/shanyiai.site/fullchain.cer;
    ssl_certificate_key /etc/nginx/certs/shanyiai.site/shanyiai.site.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on; ssl_session_cache shared:SSL:10m; ssl_session_timeout 10m;
    location = / { default_type application/json; return 200 '{"service":"zhiqing-api"}'; }
    location /api/ {
        proxy_pass http://127.0.0.1:8083/api/;
        proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s; proxy_read_timeout 120s; client_max_body_size 50m;
        add_header Access-Control-Allow-Origin "https://manage.shanyiai.site" always;
        add_header Access-Control-Allow-Methods "GET,POST,PUT,DELETE,OPTIONS,PATCH" always;
        add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,Content-Type,Range,Authorization" always;
        if ($request_method = OPTIONS) { return 204; }
    }
    location / { default_type application/json; return 404 '{"error":"not found"}'; }
}
EOF


# ════════════════════════════════════════════════
#  Step 5: 改造 docker-compose.yml + 构建数学站
# ════════════════════════════════════════════════

# 5.1 备份原 compose 文件
cd /opt/zhiqing
cp docker-compose.yml docker-compose.yml.bak.$(date +%Y%m%d)

# 5.2 最安全的方式：直接用改好的新版本替换
# （把本地的 docker-compose.multi-domain.yml 上传后重命名）
# 或者手动编辑 docker-compose.yml，做以下修改：

# 修改 app 的 ports 部分，从：
#     - "${APP_PORT:-80}:80"
# 改成：
#     - "127.0.0.1:8082:80"
#     - "127.0.0.1:8083:8080"

# 所有中间件的端口前面加 "127.0.0.1:":
#     MySQL:  "127.0.0.1:${MYSQL_PORT:-3306}:3306"
#     Redis:  "127.0.0.1:${REDIS_PORT:-6379}:6379"
#     RabbitMQ AMQP:  "127.0.0.1:${RABBITMQ_AMQP_PORT:-5672}:5672"
#     RabbitMQ Mgmt:  "127.0.0.1:${RABBITMQ_MANAGEMENT_PORT:-15672}:15672"
#     MinIO API:     "127.0.0.1:${MINIO_API_PORT:-9000}:9000"
#     MinIO Console: "127.0.0.1:${MINIO_CONSOLE_PORT:-9001}:9001"

# 在文件末尾追加数学站服务（见 docker-compose.multi-domain.yml）

# 5.3 构建数学站镜像
cd /opt/math
pip3 install markdown jinja2 beautifulsoup4 2>/dev/null || true
python3 generate_site.py
docker build -f Dockerfile.math -t zhiqing-math:latest .

# 5.4 重启全部服务
cd /opt/zhiqing
docker compose down && docker compose up -d


# ════════════════════════════════════════════════
#  Step 6: 启动 Nginx 并验证
# ════════════════════════════════════════════════

nginx -t                    # 测试配置
systemctl enable nginx     # 开机自启
systemctl start nginx      # 启动

# 验证
curl -skI https://math.shanyiai.site | head -3
curl -skI https://manage.shanyiai.site | head -3
curl -skI https://api.shanyiai.site | head -3

# 查看容器状态
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"


# ════════════════════════════════════════════════
#  常用运维命令
# ════════════════════════════════════════════════

# 更新数学站内容
cd /opt/math && python3 generate_site.py \
  && docker build -f Dockerfile.math -t zhiqing-math:latest . \
  && docker restart zhiqing-math

# 查看 Nginx 日志
tail -f /var/log/nginx/error.log

# 查看 acme.sh 证书状态
/opt/acme.sh/acme.sh --list

# 手动续约证书
/opt/acme.sh/acme.sh --renew -a

# 重启某个单独的服务
docker restart zhiqing-app
docker restart zhiqing-math
