# Render.com 免费部署指南 - FunWattle Backend

## 前提条件
- 后端代码已托管到 GitHub（公开或私有仓库都可以）

## 部署步骤

### 1. 创建 Render 账号
访问 https://render.com
- 推荐用 GitHub 账号登录

### 2. 连接 GitHub 仓库
1. 登录后点击 "New +" → "Blueprint"
2. 选择 GitHub 仓库
3. 选择 `backend/` 目录（如果有 render.yaml）

### 3. 手动部署（没有 render.yaml）
1. 点击 "New +" → "Web Service"
2. 连接 GitHub 仓库
3. 配置如下：

| 设置 | 值 |
|------|-----|
| **Name** | funwattle-backend |
| **Region** | Sydney |
| **Branch** | main |
| **Root Directory** | backend |
| **Runtime** | Python |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn wsgi:application --bind 0.0.0.0:$PORT` |

### 4. 环境变量（必填）
点击 "Environment" 添加：

| Key | Value | 说明 |
|-----|-------|------|
| DEBUG | false | 生产模式 |
| USE_SQLITE | true | 使用 SQLite 数据库（免费层推荐） |

### 5. 部署
- 点击 "Create Web Service"
- 等待构建（约 3-5 分钟）
- 成功后获得 URL: `https://funwattle-backend.onrender.com`

### 6. 验证 API
访问: `https://funwattle-backend.onrender.com/api`

---

## 部署后更新 APK

获得 URL 后，修改 `frontend/config/api.ts`：

```typescript
const API_URL = 'https://funwattle-backend.onrender.com/api';
```

然后重新构建:
```bash
cd frontend
npx eas build --platform android --profile preview
```

---

## 注意
- Render 免费层: 每月 750 小时，闲置 15 分钟会自动休眠
- 唤醒需要 30 秒左右
- 如果需要 24 小时运行，考虑付费 ($7/月)
