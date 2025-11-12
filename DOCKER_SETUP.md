# Docker 镜像源配置指南

## 问题说明

如果遇到镜像拉取失败（如 `failed to resolve source metadata`），通常是 Docker 镜像源配置问题。

## 解决方案

### 方案1：配置 Docker 镜像加速器（推荐）

#### Windows (Docker Desktop)

1. **打开 Docker Desktop**
2. **点击设置图标（齿轮）**
3. **选择 "Docker Engine"**
4. **在 JSON 配置中添加镜像源**：

```json
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com",
    "https://dockerhub.azk8s.cn"
  ]
}
```

5. **点击 "Apply & Restart"**
6. **等待 Docker 重启完成**

#### 验证配置

```bash
docker info | grep -A 10 "Registry Mirrors"
```

应该能看到配置的镜像源。

### 方案2：使用国内可用的镜像标签

如果镜像源配置后仍有问题，可以修改 Dockerfile 使用更稳定的镜像：

#### 修改 Django Dockerfile

```dockerfile
# 使用阿里云镜像
FROM registry.cn-hangzhou.aliyuncs.com/acs/python:3.9-slim

# 或使用官方镜像（如果网络允许）
FROM python:3.9
```

#### 修改 Vue Dockerfile

```dockerfile
# 使用国内镜像
FROM registry.cn-hangzhou.aliyuncs.com/acs/node:18-alpine
FROM registry.cn-hangzhou.aliyuncs.com/acs/nginx:alpine
```

### 方案3：手动拉取镜像

如果自动拉取失败，可以手动拉取：

```bash
# 拉取基础镜像
docker pull python:3.9-slim
docker pull node:18-alpine
docker pull nginx:alpine
docker pull openjdk:11-jdk-slim

# 然后重新构建
docker-compose up -d --build
```

### 方案4：使用代理（如果有）

如果有代理，可以配置 Docker 使用代理：

1. **Docker Desktop 设置**
2. **Resources → Proxies**
3. **配置代理服务器**

## 快速修复步骤

1. **配置镜像源**（按方案1）
2. **重启 Docker Desktop**
3. **清理缓存**：
```bash
docker system prune -a
```
4. **重新构建**：
```bash
docker-compose up -d --build
```

## 如果仍然失败

### 检查网络连接

```bash
# 测试镜像源连接
curl -I https://docker.mirrors.ustc.edu.cn
curl -I https://hub-mirror.c.163.com
```

### 尝试其他镜像源

在 Docker Desktop 的 Docker Engine 配置中尝试：

```json
{
  "registry-mirrors": [
    "https://dockerhub.azk8s.cn",
    "https://reg-mirror.qiniu.com",
    "https://docker.mirrors.ustc.edu.cn"
  ]
}
```

### 使用 VPN 或更换网络

如果所有镜像源都不可用，可能需要：
- 使用 VPN
- 更换网络环境
- 使用手机热点

## 验证

配置完成后，测试拉取镜像：

```bash
docker pull python:3.9-slim
```

如果成功，说明配置正确。

