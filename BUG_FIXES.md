# Bug修复记录手册 (Bug Fix Log)

> 本文档记录项目开发过程中遇到的所有Bug、解决思路和方法，帮助AI不断学习和避免重复错误。

---

## 目录索引

| 序号 | Bug类型 | 问题描述 | 严重程度 | 解决状态 |
|------|---------|----------|----------|----------|
| [001](#bug-001) | 资源加载 | 产品图片路径错误导致404 | 高 | ✅ 已解决 |
| [002](#bug-002) | 数据缺失 | 部分产品缺少真实图片 | 中 | ✅ 已解决 |
| [003](#bug-003) | 数据缺失 | 产品详情页缺少技术描述 | 中 | ✅ 已解决 |
| [004](#bug-004) | Session | 后台登录后Session丢失导致重定向循环 | 高 | ✅ 已解决 |
| [005](#bug-005) | UI展示 | 产品分类区域没有背景图片 | 低 | ✅ 已解决 |
| [006](#bug-006) | UI展示 | 博客文章没有封面图片 | 低 | ✅ 已解决 |
| [007](#bug-007) | UI展示 | 关于我们页面没有图片 | 低 | ✅ 已解决 |
| [008](#bug-008) | CSS布局 | 产品列表页按钮高度不一致 | 低 | ✅ 已解决 |

---

## Bug详细记录

### Bug-001: 产品图片路径错误导致404

**发现时间**: 项目初期  
**影响范围**: 前台产品列表、产品详情页  
**严重程度**: 高

#### 问题描述
产品图片路径格式不正确，导致浏览器无法加载图片，显示404错误。

#### 错误表现
```
GET /static/images/products/scrubber-x2000.jpg 404 (Not Found)
```

#### 根因分析
1. 数据库中存储的图片路径是旧格式：`/images/scrubber-x2000.jpg`
2. 实际图片存储在：`/static/images/products/` 目录下
3. 路径前缀不一致导致资源加载失败

#### 解决方案
1. **修正模板路径**: 确保模板中使用正确的静态资源路径前缀
2. **更新数据库**: 批量更新所有产品的图片路径
```sql
UPDATE products SET image = '/static/images/products/' || substr(image, 9) WHERE image LIKE '/images/%';
```
3. **验证图片文件**: 确认物理文件存在

#### 预防措施
- 新增产品时，图片路径必须以 `/static/images/products/` 开头
- 上传图片后立即验证文件是否存在

---

### Bug-002: 部分产品缺少真实图片

**发现时间**: 数据导入后  
**影响范围**: 产品列表页  
**严重程度**: 中

#### 问题描述
部分示例产品没有对应的图片文件，显示默认图标。

#### 根因分析
1. 初始化数据时使用了占位图片路径
2. 实际图片文件未下载或不存在

#### 解决方案
1. **删除无效产品**: 删除没有真实图片的示例产品
```sql
DELETE FROM products WHERE name IN ('Compact Floor Scrubber Mini 500', 'Compact Floor Sweeper Compact 100');
```
2. **爬取真实数据**: 从源网站爬取真实产品信息和图片

#### 预防措施
- 导入数据前验证所有资源文件是否存在
- 建立"图片路径有效性检查"机制

---

### Bug-003: 产品详情页缺少技术描述

**发现时间**: 功能完善阶段  
**影响范围**: 产品详情页  
**严重程度**: 中

#### 问题描述
产品详情页的"产品特点"和"技术规格"区域为空，没有显示任何内容。

#### 根因分析
1. 数据库中 `features` 和 `specifications` 字段为空
2. 初始数据导入时只导入了基本信息，未导入详细参数

#### 解决方案
1. **重新爬取数据**: 从源网站获取完整的 features 和 specifications
2. **数据格式**: 使用 JSON 格式存储
```json
// features 字段格式
["Cleaning width: 50cm", "Tank capacity: 60L", "Working speed: 4.5 km/h"]

// specifications 字段格式
{"voltage": "24V", "cleaning_efficiency": "1800 m²/h", "noise_level": "68 dB"}
```

#### 预防措施
- 数据导入时确保所有字段完整性
- 建立数据完整性检查脚本

---

### Bug-004: 后台登录后Session丢失导致重定向循环

**发现时间**: 后台登录功能测试  
**影响范围**: 后台管理系统  
**严重程度**: 高

#### 问题描述
后台登录成功后，页面陷入无限重定向循环，无法进入仪表盘。

#### 错误表现
```
ERR_TOO_MANY_REDIRECTS
```

#### 根因分析
1. 登录成功后使用 `redirect(url_for('admin_dashboard'))`
2. 预览窗口（iframe）中 Session 无法正常传递
3. `@login_required` 装饰器检测不到 Session，再次重定向到登录页

#### 解决方案
**方案**: 登录成功后直接渲染 Dashboard 页面，避免重定向
```python
# 原代码（有问题）
return redirect(url_for('admin_dashboard'))

# 修复后
return render_template('admin/dashboard.html', 
                       login_success=True,
                       products_count=products_count,
                       ...)

# 同时在 dashboard 添加登录成功提示
{% if login_success %}
<div class="alert alert-success">登录成功！欢迎使用后台管理系统。</div>
{% endif %}
```

#### 预防措施
- 涉及 Session 的功能要考虑 iframe 环境
- 测试时使用多种浏览器环境

---

### Bug-005: 产品分类区域没有背景图片

**发现时间**: UI优化阶段  
**影响范围**: 首页  
**严重程度**: 低

#### 问题描述
首页"Our Product Categories"区域只显示图标，没有背景图片，视觉效果不佳。

#### 根因分析
1. 模板只使用了 Font Awesome 图标
2. 没有配置背景图片

#### 解决方案
使用内联样式添加背景图片，利用CSS渐变覆盖层确保文字可读：
```html
<a href="..." class="category-card" 
   style="background-image: url('/static/images/products/xxx.webp'); 
          background-size: cover; 
          background-position: center;">
    <div class="category-content">
        <h3>Floor Scrubbers</h3>
        ...
    </div>
</a>
```

#### 预防措施
- UI设计时考虑图片资源
- 使用真实产品图片增强视觉效果

---

### Bug-006: 博客文章没有封面图片

**发现时间**: UI优化阶段  
**影响范围**: 博客列表页、博客详情页  
**严重程度**: 低

#### 问题描述
博客文章卡片只显示图标，没有封面图片。

#### 根因分析
1. 数据模型有 `featured_image` 字段，但未使用
2. 后台表单没有封面图片输入
3. 后端路由没有处理该字段

#### 解决方案
1. **后端路由**: 添加 `featured_image` 字段处理
```python
# admin_blog_add
post = BlogPost(
    ...
    featured_image=request.form.get('featured_image'),
    ...
)

# admin_blog_edit
post.featured_image = request.form.get('featured_image')
```

2. **后台表单**: 添加封面图片URL输入框
```html
<div class="form-group">
    <label for="featured_image">封面图片URL</label>
    <input type="text" name="featured_image" ...>
</div>
```

3. **前台模板**: 显示封面图片，无图时使用分类默认图
```html
{% if post.featured_image %}
    <img src="{{ post.featured_image }}" ...>
{% elif post.category == 'news' %}
    <img src="/static/images/products/xxx.webp" ...>
{% endif %}
```

#### 预防措施
- 新增数据模型字段时，同步更新表单和路由
- 为没有图片的内容设置默认图片

---

### Bug-007: 关于我们页面没有图片

**发现时间**: UI优化阶段  
**影响范围**: 关于我们页面  
**严重程度**: 低

#### 问题描述
关于我们页面只显示图标，缺少真实的产品图片展示。

#### 解决方案
1. 公司介绍右侧添加产品图片
2. 新增"Gallery"产品展示区域，展示4张产品图片

---

### Bug-008: 产品列表页按钮高度不一致

**发现时间**: UI细节优化  
**影响范围**: 产品列表页  
**严重程度**: 低

#### 问题描述
产品描述长度不同导致卡片高度不一致，"View Details"和"Get Quote"按钮位置不对齐。

#### 根因分析
产品描述文字长度不一，导致 `.product-description` 高度不同，进而影响按钮位置。

#### 解决方案
使用 Flexbox 布局，让按钮始终在卡片底部对齐：
```css
.product-card {
    display: flex;
    flex-direction: column;
    height: 100%;
}

.product-info {
    display: flex;
    flex-direction: column;
    flex-grow: 1;
}

.product-description {
    flex-grow: 1;
}
```

#### 关键知识点
- **Flexbox 卡片等高布局**: 父容器 `display: flex; flex-direction: column;`，子元素 `flex-grow: 1` 自动填充剩余空间
- **Grid + Flexbox 组合**: 外层 Grid 等宽，内层 Flex 等高

#### 预防措施
- 卡片式布局优先考虑 Flexbox
- 测试时使用不同长度的内容验证布局稳定性

---

## 经验总结与规律

### 一、资源路径类Bug

**普遍规律**:
> 静态资源路径问题通常源于"路径前缀不一致"。解决方案是统一使用项目约定的路径格式，并在模板中集中管理。

**AI提示词模板**:
```
检查所有静态资源路径：
1. 图片路径必须以 /static/images/ 开头
2. CSS/JS路径必须以 /static/ 开头
3. 数据库存储的路径与实际文件位置要一致
4. 使用 glob_file 验证文件是否存在
```

### 二、数据完整性类Bug

**普遍规律**:
> 数据不完整往往是因为"只关注主流程，忽略细节字段"。解决方案是在数据导入/创建时建立完整性检查清单。

**AI提示词模板**:
```
数据完整性检查清单：
1. 必填字段是否都有值？
2. 外键关联是否正确？
3. JSON格式字段是否有效？
4. 枚举值是否在允许范围内？
5. 图片/文件路径对应的物理文件是否存在？
```

### 三、Session/认证类Bug

**普遍规律**:
> Session 问题在 iframe 环境中容易出问题。解决方案是避免不必要的重定向，或使用不同的认证传递方式。

**AI提示词模板**:
```
Session 问题排查步骤：
1. 确认 Session 配置正确（SECRET_KEY, cookie设置）
2. 检查是否在 iframe 环境中运行
3. 考虑使用 JWT Token 替代 Session
4. 登录成功后可考虑直接渲染而非重定向
```

### 四、UI布局类Bug

**普遍规律**:
> 布局不一致通常是因为"内容长度变化导致容器高度变化"。解决方案是使用 Flexbox 固定布局结构。

**AI提示词模板**:
```
卡片等高布局最佳实践：
1. 外层容器：display: grid（等宽排列）
2. 卡片容器：display: flex; flex-direction: column; height: 100%;
3. 内容区域：flex-grow: 1（自动填充）
4. 按钮区域：固定在底部

这样无论内容多长，按钮都在底部对齐。
```

### 五、图片缺失类Bug

**普遍规律**:
> 图片缺失问题应该从"数据库字段 -> 后端路由 -> 前端表单 -> 前端模板"全链路检查。

**AI提示词模板**:
```
图片功能完整实现检查：
1. 数据库：是否有 image/featured_image 字段？
2. 后端路由：是否处理了图片字段？
3. 前端表单：是否有图片上传/URL输入？
4. 前端模板：是否显示图片？是否有默认图兜底？
5. 物理文件：图片是否真实存在？
```

---

## 项目特定规则

### RONLON项目资源路径规范
- 产品图片: `/static/images/products/xxx.webp`
- 博客封面: `/static/images/blog/xxx.jpg` 或使用产品图
- 分类默认图: 使用真实产品图片

### 数据格式规范
- features: JSON数组 `["特性1", "特性2"]`
- specifications: JSON对象 `{"参数名": "参数值"}`

### 后台登录特殊处理
- 登录成功后直接渲染 Dashboard，不使用 redirect
- 添加 `login_success` 参数显示欢迎信息

---

## 更新日志

| 日期 | 更新内容 | 更新人 |
|------|----------|--------|
| 2026-02-20 | 创建文档，记录8个Bug及解决方案 | AI Assistant |

---

*本文档将持续更新，每次遇到新Bug时必须记录在此。*
