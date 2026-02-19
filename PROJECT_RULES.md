# 项目规则与配置 (Project Rules & Configuration)

> 本文档记录项目的关键配置信息、部署规则和开发规范，AI在每次执行任务时必须先阅读此文件。

---

## 项目基本信息

| 配置项 | 值 |
|--------|-----|
| **项目名称** | RONLON 工业洗地机外贸独立站 |
| **技术栈** | Python Flask 3.0 + SQLite + HTML/CSS/JS |
| **SSH服务器目录** | `w13-ronlonsweeper` |
| **SSH服务器进程名称** | `w13-ronlonsweeper` |
| **开发端口** | 5000 (本地) / 8009 (生产) |
| **数据库** | SQLite (`industrial_cleaning.db`) |
| **域名** | `ronlonsweeper.com` |

---

## Cloudflare 配置

### 域名信息
| 配置项 | 值 |
|--------|-----|
| **域名** | `ronlonsweeper.com` |
| **托管平台** | Cloudflare |

### API认证信息
| 配置项 | 值 |
|--------|-----|
| **API Token** | `oBndPGnDkbCpSRRODNrtlVIfJUZXhSQacE4-enbU` |
| **Account ID** | `1d0ffcf050ee5df3adcc3c3c9c2e4554` |
| **Zone ID** | `b703badd5e7b8802de8be179328cb56a` |

### Cloudflare API 使用

**Base URL**: `https://api.cloudflare.com/client/v4`

**请求头**:
```
Authorization: Bearer oBndPGnDkbCpSRRODNrtlVIfJUZXhSQacE4-enbU
Content-Type: application/json
```

**常用API端点**:
```bash
# 获取Zone列表
GET /zones?name=ronlonsweeper.com

# 获取DNS记录
GET /zones/{zone_id}/dns_records

# 添加DNS记录
POST /zones/{zone_id}/dns_records

# 更新DNS记录
PUT /zones/{zone_id}/dns_records/{record_id}

# 删除DNS记录
DELETE /zones/{zone_id}/dns_records/{record_id}
```

**示例 - 获取Zone ID**:
```bash
curl -X GET "https://api.cloudflare.com/client/v4/zones?name=ronlonsweeper.com" \
  -H "Authorization: Bearer oBndPGnDkbCpSRRODNrtlVIfJUZXhSQacE4-enbU" \
  -H "Content-Type: application/json"
```

### 当前DNS记录
| 记录名称 | 类型 | 内容 | 代理状态 |
|----------|------|------|----------|
| `ronlonsweeper.com` | A | `206.168.149.26` | 已代理 ✅ |
| `www.ronlonsweeper.com` | A | `206.168.149.26` | 已代理 ✅ |
| `*.ronlonsweeper.com` | A | `206.168.149.26` | 已代理 ✅ |
| `ronlonsweeper.com` | MX | `route1/2/3.mx.cloudflare.net` | 邮件路由 |
| `ronlonsweeper.com` | TXT | SPF记录 | - |

### 名称服务器
- `martha.ns.cloudflare.com`
- `nitin.ns.cloudflare.com`

---

## 部署配置

### SSH服务器路径
```
~/w13-ronlonsweeper/
```

### 进程管理
```bash
# 查看进程状态
ps aux | grep w13-ronlonsweeper

# 重启服务
pm2 restart w13-ronlonsweeper

# 查看日志
pm2 logs w13-ronlonsweeper
```

### 端口配置
- 本地开发: `5000`
- 生产环境: `8009`

---

## 数据库规则（死规则）

### 禁止删除数据库
```
🚫 绝对禁止删除数据库文件 industrial_cleaning.db
🚫 绝对禁止执行 db.drop_all()
🚫 绝对禁止删除任何数据表
```

### 数据安全
- 所有产品数据已从 scrubbersweeper.com 爬取完成
- 产品图片已下载到 `/static/images/products/`
- 修改数据库结构前必须备份

---

## 后台管理

### 管理员账号
| 字段 | 值 |
|------|-----|
| 用户名 | `admin` |
| 密码 | `admin123` |
| 登录地址 | `/admin/login` |

### 后台功能
- 产品管理 (CRUD)
- 博客管理 (CRUD)
- 留言管理
- 状态切换

---

## 前端规范

### 品牌名称
- **品牌**: RONLON
- 显示位置: Logo、Title、版权信息

### 产品页面规则
- **不显示价格**: 产品列表和详情页不显示价格
- **询价引导**: 使用 "Get Quote" 按钮引导用户询价

### 联系信息
| 项目 | 值 |
|------|-----|
| 电话 | +86 180 6663 3292 |
| 邮箱 | sales@ronlon.com |
| 地址 | No. 888 Industrial Park, Zhangjiagang City, Jiangsu Province, China |
| 营业时间 | Mon-Fri: 8:00 AM - 6:00 PM (GMT+8) |

---

## 产品数据

### 数据统计
| 分类 | 数量 |
|------|------|
| 洗地机 (floor-scrubber) | 41 |
| 扫地机 (floor-sweeper) | 25 |
| **总计** | **66** |

### 图片存储
- 路径: `/static/images/products/`
- 格式: WebP / JPG
- 命名: 产品名称 slug 格式

### 数据字段格式
```json
// features 字段 (JSON数组)
["Cleaning width: 50cm", "Tank capacity: 60L"]

// specifications 字段 (JSON对象)
{"voltage": "24V", "cleaning_efficiency": "1800 m²/h"}
```

---

## 分页配置

| 页面 | 每页显示 |
|------|----------|
| 产品列表 | 21 个产品 |
| 博客列表 | 10 篇文章 |

---

## Git配置

### 远程仓库
```
gitee: https://gitee.com/cn20004/w13ronlonsweeper-python.git
```

### 提交规范
- `feat:` 新功能
- `fix:` Bug修复
- `docs:` 文档更新
- `style:` 样式调整
- `refactor:` 代码重构
- `chore:` 其他杂项

---

## AI任务执行规则

### 执行前必读
1. ✅ 阅读 `PROJECT_RULES.md` 了解项目配置
2. ✅ 阅读 `BUG_FIXES.md` 避免重复错误
3. ✅ 检查数据库是否存在，禁止删除

### 代码修改后
1. ✅ 验证服务运行状态
2. ✅ 更新 BUG_FIXES.md（如有新Bug）
3. ✅ 提交代码到Git仓库

### 部署流程
1. SSH连接服务器
2. 进入 `w13-ronlonsweeper` 目录
3. `git pull` 拉取最新代码
4. `pm2 restart w13-ronlonsweeper` 重启服务

---

## 更新日志

| 日期 | 更新内容 |
|------|----------|
| 2026-02-20 | 创建项目规则文件，记录SSH配置和部署信息 |

---

*此文件为项目核心配置，任何修改需谨慎操作。*
