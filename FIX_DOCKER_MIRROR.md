# 快速修复 Docker 镜像拉取问题

## 问题原因
Docker 无法从镜像源拉取基础镜像（python:3.9-slim, node:18-alpine 等），通常是镜像源配置问题。

## 立即解决方案

### 步骤1：配置 Docker 镜像加速器

#### Windows Docker Desktop

1. **打开 Docker Desktop**
2. **点击右上角设置图标（齿轮⚙️）**
3. **选择左侧 "Docker Engine"**
4. **在 JSON 配置区域，添加或修改为：**

```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "registry-mirrors": [
    "https://dockerhub.azk8s.cn",
    "https://reg-mirror.qiniu.com",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com"
  ]
}
```

5. **点击右下角 "Apply & Restart"**
6. **等待 Docker 完全重启**（可能需要1-2分钟）

### 步骤2：验证配置

打开 PowerShell，运行：

```powershell
docker info | Select-String "Registry Mirrors"
```

应该能看到配置的镜像源列表。

### 步骤3：清理并重新构建

```powershell
# 清理未使用的镜像和缓存
docker system prune -a

# 重新构建（这次应该能成功拉取镜像）
docker-compose up -d --build
```

## 如果仍然失败

### 方案A：手动拉取镜像

```powershell
# 先手动拉取基础镜像
docker pull python:3.9-slim
docker pull node:18-alpine
docker pull nginx:alpine
docker pull openjdk:11-jdk-slim

# 然后重新构建
docker-compose up -d --build
```

### 方案B：使用备选镜像源

如果上述镜像源都不可用，尝试：

1. **更换网络**（使用手机热点或 VPN）
2. **使用其他镜像源**，在 Docker Engine 配置中尝试：

```json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://docker.nju.edu.cn"
  ]
}
```

### 方案C：使用国内镜像仓库

修改 Dockerfile 使用国内镜像（需要修改 Dockerfile）：

**docker/Dockerfile.django**:
```dockerfile
# 备选：使用阿里云镜像
FROM registry.cn-hangzhou.aliyuncs.com/acs/python:3.9
```

**docker/Dockerfile.vue**:
```dockerfile
# 备选：使用阿里云镜像
FROM registry.cn-hangzhou.aliyuncs.com/acs/node:18-alpine as build
...
FROM registry.cn-hangzhou.aliyuncs.com/acs/nginx:alpine
```

## 测试网络连接

在 PowerShell 中测试镜像源是否可用：

```powershell
# 测试镜像源
Test-NetConnection dockerhub.azk8s.cn -Port 443
Test-NetConnection reg-mirror.qiniu.com -Port 443
```

## 常见问题

### Q: 配置后仍然失败？
A: 尝试：
1. 完全退出并重启 Docker Desktop
2. 检查防火墙设置
3. 尝试使用 VPN 或更换网络

### Q: 如何知道镜像源是否生效？
A: 运行 `docker info`，查看 "Registry Mirrors" 部分

### Q: 可以同时配置多个镜像源吗？
A: 可以，Docker 会按顺序尝试

## 推荐配置（复制到 Docker Engine）

```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "registry-mirrors": [
    "https://dockerhub.azk8s.cn",
    "https://reg-mirror.qiniu.com",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com",
    "https://docker.m.daocloud.io"
  ]
}
```

配置完成后，重启 Docker Desktop，然后重新运行：

```powershell
docker-compose up -d --build
```

