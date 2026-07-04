# shanyiai.site 多域名 HTTPS 部署与运维手册

> 最后更新：2026-07-04

---

## 目录

- [1. 架构说明](#1-架构说明)
- [2. 域名规划](#2-域名规划)
- [3. 首次部署流程](#3-首次部署流程)
- [4. 部署中常见问题](#4-部署中常见问题)
- [5. 日常运维](#5-日常运维)
- [6. SSL 证书说明](#6-ssl-证书说明)
- [7. 内容更新指南](#7-内容更新指南)
- [8. 故障排查](#8-故障排查)
- [9. 附录](#9-附录)

---

## 1. 架构说明

### 整体架构

```
用户浏览器
    │
    ▼
DNSPod（DNS 解析） → 150.158.43.55（腾讯云服务器）
    │
    ▼
宿主 Nginx（监听 80/443，SSL 终结）
    │
    ├─ math.shanyiai.site  →  http://127.0.0.1:8081  →  zhiqing-math 容器
    ├─ manage.shanyiai.site →  http://127.0.0.1:8082  →  zhiqing-app Nginx（前端SPA）
    ├─ api.shanyiai.site    →  http://127.0.0.1:8083  →  zhiqing-app Java（API后端）
    └─ shanyiai.site        →  /var/www/shanyiai/site（导航页，待建）
```

### 关键决策点

- **宿主 Nginx 代理，不在容器内做 SSL**：所有 SSL 在宿主 Nginx 终结，Docker 容器只监听 127.0.0.1，不对外暴露任何端口
- **泛域名证书**：`*.shanyiai.site`，使用 Let's Encrypt + DNS-01 验证，自动续签
- **Docker 网络**：容器间通过 `zhiqing-net` 内部网络互通

### 服务器配置

| 配置项 | 值 |
|--------|-----|
| IP | 150.158.43.55 |
| 系统 | 腾讯云 OpenCloudOS |
| 内存 | 4 GB |
| SSH | 密钥登录，Termius |
| 文件传输 | Termius SFTP 拖拽上传 |

### 内存分配

| 服务 | 限制 | 说明 |
|------|------|------|
| MySQL (zhiqing-mysql) | 800m | 数据库 |
| RabbitMQ (zhiqing-rabbitmq) | 512m | 消息队列 |
| 智擎 App (zhiqing-app) | 768m | 主应用 |
| Redis (zhiqing-redis) | 128m | 缓存 |
| MinIO (zhiqing-minio) | 128m | 对象存储 |
| 数学站 (zhiqing-math) | 64m | 静态网站 |

### 数据持久化（重要！）

所有容器使用 **Docker 命名卷（named volumes）** 或 **宿主挂载** 持久化数据：

| 服务 | 挂载类型 | 挂载目标 | 存什么 |
|------|---------|---------|--------|
| MySQL (zhiqing-mysql) | 命名卷 `mysql-data` | `/var/lib/mysql` | 数据库所有数据 |
| Redis (zhiqing-redis) | 命名卷 `redis-data` | `/data` | 缓存持久化 |
| RabbitMQ (zhiqing-rabbitmq) | 命名卷 `rabbitmq-data` | `/var/lib/rabbitmq` | 消息队列数据 |
| MinIO (zhiqing-minio) | 命名卷 `minio-data` | `/data` | 对象存储文件 |
| 智擎 App (zhiqing-app) | 无 | — | 数据全部存于 MySQL/MinIO |
| 数学站 (zhiqing-math) | 宿主目录 | `/opt/math/output:/usr/share/nginx/html` | 静态网页文件 |

> 命名卷存储位置：`/var/lib/docker/volumes/`。重新安装 Docker 或重装系统后这些卷会丢失。

#### 数据备份建议

建议定期导出 MySQL 数据库到宿主机目录：

```bash
# 导出全部数据到宿主机（建议 cron 每天执行）
docker exec zhiqing-mysql mysqldump \
    -u root -p'${MYSQL_ROOT_PASSWORD}' \
    --all-databases --single-transaction \
    > /opt/backups/zhiqing-db-$(date +%Y%m%d).sql

# 仅保留最近 7 天的备份
find /opt/backups -name 'zhiqing-db-*.sql' -mtime +7 -delete
```

> 如果将来更换服务器，需要在新服务器上：创建同名命名卷 → `docker compose up -d` → 导入备份 → 恢复数据。

---

## 2. 域名规划

| 域名 | 用途 | 目标端口 | A 记录 |
|------|------|---------|--------|
| `shanyiai.site` | 主站导航页（待建） | `/var/www/shanyiai/site` | @ → 150.158.43.55 |
| `math.shanyiai.site` | 数学知识库 | zhiqing-math:8081 | math → 150.158.43.55 |
| `manage.shanyiai.site` | 智擎管理后台 | zhiqing-app:8082 | manage → 150.158.43.55 |
| `api.shanyiai.site` | 智擎 API | zhiqing-app:8083 | api → 150.158.43.55 |

### DNS 操作（DNSPod）

在 [dnspod.cn](https://dnspod.cn) → 控制台 → `shanyiai.site` → 添加 4 条 A 记录：

```
@       A   150.158.43.55
math    A   150.158.43.55
manage  A   150.158.43.55
api     A   150.158.43.55
```

### 关于 ICP 备案

- 域名是腾讯云购买的，服务器也是腾讯云国内节点，**必须 ICP 备案后才能被公网正常访问**
- 只备案顶级域名 `shanyiai.site`，所有二级域名自动覆盖
- 备案流程：腾讯云控制台 → 网站备案 → 提交（5~20 工作日）
- **备案下来之前**：修改本机 hosts 文件即可正常访问

#### Windows hosts 设置

1. 以管理员身份打开记事本
2. 打开 `C:\Windows\System32\drivers\etc\hosts`（文件类型选「所有文件」）
3. 末尾添加：
   ```
   150.158.43.55  math.shanyiai.site
   150.158.43.55  manage.shanyiai.site
   150.158.43.55  api.shanyiai.site
   150.158.43.55  shanyiai.site
   ```
4. 保存后，管理员 CMD 执行 `ipconfig /flushdns`
5. 浏览器访问 `https://math.shanyiai.site`

---

## 3. 首次部署流程

### 3.1 准备

- 服务器上已有 `/opt/math/`（数学站文件）和 `/opt/zhiqing/aps/`（智擎项目）
- DNSPod 已添加 4 条 A 记录
- 准备好 DNSPod API Token（控制台 → API 密钥）

### 3.2 一键部署脚本

文件：`deploy-multi-domain.sh`

上传到服务器任意目录，以 root 执行：

```bash
bash deploy-multi-domain.sh
```

脚本会按顺序执行 9 个步骤：

| Step | 操作 | 说明 |
|------|------|------|
| 1/9 | 环境确认 | 检查 root、收集 DNSPod Token |
| 2/9 | SSL 证书申请 | 安装 acme.sh → DNS-01 验证 → 泛域名证书 → 自动安装到 Nginx 目录 |
| 3/9 | 安装宿主 Nginx | yum/apt 安装 + 目录结构准备 |
| 4/9 | Nginx 主配置 | 写入 `/etc/nginx/nginx.conf` |
| 5/9 | 多站点配置 | 4 个域名各自的 vhost 配置（SSL + 反向代理） |
| 6/9 | Docker Compose 改造 | 端口收归 127.0.0.1 + 内存限制 + 追加数学站服务 |
| 7/9 | 构建数学站镜像 | 创建 Dockerfile.math → 构建 zhiqing-math 镜像 |
| 8/9 | 重启 Docker 服务 | `docker compose down && docker compose up -d` |
| 9/9 | 启动 Nginx + 验证 | 开启 SSL 监听，验证各站点 |

### 3.3 首次部署后验证

```bash
# 检查容器状态
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# 预期输出：所有容器 healthy

# 检查 Nginx 端口
ss -tlnp | grep -E ':80|:443'

# 服务器本地验证
curl -k -I https://math.shanyiai.site
curl -k -I https://manage.shanyiai.site
curl -k -I https://api.shanyiai.site
```

---

## 4. 部署中常见问题

### 4.1 acme.sh 默认 CA 变为 ZeroSSL

**现象**：`acme.sh is using ZeroSSL as default CA now. Please update your account with an email address first.`

**原因**：acme.sh 3.x 默认 CA 从 Let's Encrypt 切换为 ZeroSSL，ZeroSSL 要求先邮箱注册。

**修复**：在 `--issue` 之前强制切回 Let's Encrypt。

### 4.2 证书安装目录不存在

**现象**：`touch: cannot touch '/etc/nginx/certs/shanyiai.site/shanyiai.site.key': No such file or directory`

**原因**：Step 2 安装证书时目标目录还没创建（在 Step 3 才创建）。

**修复**：Step 2 开头先 `mkdir -p` 创建证书目录。

### 4.3 acme.sh exit code 2 导致脚本退出

**现象**：`Domains not changed. Skipping.` 后脚本直接退出。

**原因**：acme.sh 在证书已有效时返回 exit code 2，脚本开头有 `set -e` 导致中断。

**修复**：捕获 exit code，2 视为正常跳过，显式调用 `--install-cert`。

### 4.4 MySQL query_cache_type 兼容性

**现象**：`[ERROR] [Server] unknown variable 'query_cache_type=0'.`

**原因**：MySQL 8.0 已移除 `query_cache_type` 参数，但 docker-compose.yml 中还在传。

**修复**：删除含有 `query_cache_type` 的行。

```bash
cd /opt/zhiqing/aps
sed -i '/query_cache_type/d' docker-compose.yml
```

### 4.5 RabbitMQ healthcheck 拼写错误

**现象**：RabbitMQ 容器日志正常启动，但一直 unhealthy。

**原因**：healthcheck 命令写成了 `rabbitctl`，实际是 `rabbitmqctl`。

**修复**：

```bash
cd /opt/zhiqing/aps
python3 -c "
with open('docker-compose.yml', 'r') as f:
    c = f.read()
c = c.replace('\"rabbitctl\"', '\"rabbitmqctl\"')
with open('docker-compose.yml', 'w') as f:
    f.write(c)
"
```

### 4.6 内存限制与保留冲突

**现象**：`Minimum memory limit can not be less than memory reservation limit.`

**原因**：同时设置了 `limits.memory` 和 `reservations.memory`，且 `reservations` 大于 `limits`。

**修复**：删除所有 `reservations` 块。

```bash
cd /opt/zhiqing/aps
python3 -c "
import re
with open('docker-compose.yml', 'r') as f:
    c = f.read()
c = re.sub(r'reservations:.*?memory:\s*\d+m', '', c, flags=re.DOTALL)
with open('docker-compose.yml', 'w') as f:
    f.write(c)
"
```

### 4.7 Dockerfile.math 中 nginx 变量被 printf 转义

**现象**：`nginx: [emerg] invalid variable name`，容器一直 restarting。

**原因**：Dockerfile 中用 `printf` 生成 nginx 配置，`$uri` 等变量被 shell 转义。

**修复**：将 `Dockerfile.math` 中的 nginx 配置改为 `cat << 'EOF'` 写入。

---

## 5. 日常运维

### 5.1 查看所有服务状态

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

### 5.2 重启单个服务

```bash
# 数学站
docker restart zhiqing-math

# 智擎应用
docker restart zhiqing-app

# 数据库
docker restart zhiqing-mysql
```

### 5.3 重启全部服务

```bash
cd /opt/zhiqing/aps
docker compose restart
```

### 5.4 查看日志

```bash
# 全部服务日志（实时追踪）
cd /opt/zhiqing/aps
docker compose logs -f

# 单容器日志
docker logs -f zhiqing-math
docker logs -f zhiqing-app
docker logs -f zhiqing-mysql
docker logs -f zhiqing-rabbitmq
docker logs -f zhiqing-redis
docker logs -f zhiqing-minio

# Nginx 日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### 5.5 停止/启动全部

```bash
# 停止
cd /opt/zhiqing/aps
docker compose stop

# 启动
docker compose start

# 完整重启（重建容器）
docker compose down
docker compose up -d
```

### 5.6 Nginx 相关

```bash
# 测试配置语法
nginx -t

# 重新加载配置
nginx -s reload

# 查看 Nginx 状态
systemctl status nginx

# 启动/停止/重启
systemctl start nginx
systemctl stop nginx
systemctl restart nginx
```

---

## 6. SSL 证书说明

### 证书信息

- **域名**：`*.shanyiai.site` + `shanyiai.site`
- **CA**：Let's Encrypt
- **有效期**：90 天
- **自动续签**：acme.sh cron 到期前 30 天自动续签
- **Nginx 证书路径**：`/etc/nginx/certs/shanyiai.site/`

### 自动续签机制

```bash
# acme.sh 续签 cron（已自动安装）
crontab -l | grep acme.sh

# 应该能看到类似：
# 42 3 * * * /opt/acme.sh/.acme.sh/acme.sh --cron --home /opt/acme.sh > /dev/null
```

### 手动续签

```bash
/opt/acme.sh/acme.sh --renew -d shanyiai.site -d '*.shanyiai.site' --force
/opt/acme.sh/acme.sh --install-cert -d shanyiai.site \
    --key-file /etc/nginx/certs/shanyiai.site/shanyiai.site.key \
    --fullchain-file /etc/nginx/certs/shanyiai.site/fullchain.cer \
    --reloadcmd "nginx -s reload"
```

### 强制切换 CA

```bash
# 切回 Let's Encrypt（如有需要）
/opt/acme.sh/acme.sh --set-default-ca --server letsencrypt
```

---

## 7. 内容更新指南

### 7.1 更新数学站内容

数学站是静态网站，已使用 volume 挂载，更新后即时生效：

```bash
# 1. 在本地生成好 output 目录（含所有 .html 文件）
# 2. 通过 Termius SFTP 上传到 /opt/math/output/

# 3. 直接刷新浏览器即可（Ctrl + F5），无需重启容器！

# 如果需要重启（极少数情况）
docker restart zhiqing-math
```

### 7.2 更新智擎后端

```bash
cd /opt/zhiqing/aps

# 1. 本地打包新 jar
# 2. SFTP 上传 jar 到服务器

# 3. 重建镜像 + 重启
docker compose build zhiqing-app
docker compose up -d --force-recreate zhiqing-app

# 4. 查看日志确认启动成功
docker logs -f zhiqing-app --tail 50
```

### 7.3 更新 Nginx 配置

配置文件在 `/etc/nginx/conf.d/sites/` 下：

```bash
# 列出所有站点配置
ls -la /etc/nginx/conf.d/sites/

# 修改后测试并重载
nginx -t
nginx -s reload
```

| 文件 | 对应域名 |
|------|---------|
| `00-ssl-redirect.conf` | HTTP → HTTPS 跳转 |
| `20-math-shanyiai.site.conf` | math.shanyiai.site |
| `30-manage-shanyiai.site.conf` | manage.shanyiai.site |
| `40-api-shanyiai.site.conf` | api.shanyiai.site |

---

## 8. 故障排查

### 8.1 某容器 unhealthy

```bash
# 先看日志
docker logs <容器名> --tail 50

# 看健康检查详情
docker inspect <容器名> --format='{{json .State.Health}}' | python3 -m json.tool
```

### 8.2 容器端口连不上

检查容器是否在监听正确的端口：

```bash
docker exec <容器名> ss -tlnp
```

### 8.3 缓存问题

如果浏览器访问还是旧页面：

```cmd
# Windows
ipconfig /flushdns
```

或在浏览器按 `Ctrl + F5` 强制刷新。

### 8.4 磁盘空间不足

```bash
df -h
docker system df
docker system prune -f      # 清理无用镜像/容器/网络
```

---

## 9. 附录

### 关键文件路径

| 路径 | 说明 |
|------|------|
| `/opt/math/` | 数学站源码目录 |
| `/opt/math/output/` | 数学站静态文件 |
| `/opt/math/Dockerfile.math` | 数学站 Docker 构建文件 |
| `/opt/zhiqing/aps/` | 智擎项目根目录 |
| `/opt/zhiqing/aps/docker-compose.yml` | Docker 编排文件 |
| `/etc/nginx/nginx.conf` | Nginx 主配置 |
| `/etc/nginx/conf.d/sites/` | 站点配置目录 |
| `/etc/nginx/certs/shanyiai.site/` | SSL 证书目录 |
| `/root/.acme.sh/` | acme.sh 安装目录 + 证书源文件 |
| `/var/www/shanyiai/site/` | 主站导航页（待建） |

### 常用 Docker 命令速查

```bash
docker ps                     # 查看运行中容器
docker ps -a                  # 查看所有容器（含停止的）
docker images                 # 查看镜像列表
docker logs -f <容器名>        # 看日志
docker restart <容器名>        # 重启容器
docker stop <容器名>           # 停止容器
docker rm <容器名>             # 删除容器
docker compose logs -f        # docker-compose 日志
docker system df              # 磁盘占用
docker system prune -f        # 清理未使用资源
```

### 一键维护脚本

如果需要批量执行常见操作，可以直接在服务器上执行：

```bash
# 查看服务概览（推荐先执行这个）
echo "=== 容器状态 ===" && \
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" && \
echo "" && echo "=== Nginx 端口 ===" && \
ss -tlnp | grep -E ':80|:443' && \
echo "" && echo "=== 磁盘 ===" && \
df -h / | tail -1
```
