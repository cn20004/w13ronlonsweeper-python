#!/usr/bin/env python3
"""
数据库初始化脚本
运行此脚本来创建数据库表和导入产品数据
"""

import json
import os
from app import app
from models import db, Admin, Product, BlogPost
import slugify

def init_database():
    """初始化数据库"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        print("✅ 数据库表创建成功")
        
        # 创建默认管理员
        if Admin.query.count() == 0:
            admin = Admin(
                username='admin',
                email='admin@ronlon.com'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ 创建默认管理员: admin / admin123")
        else:
            print("ℹ️ 管理员已存在，跳过创建")
        
        # 导入产品数据
        if Product.query.count() == 0:
            import_products()
        else:
            print(f"ℹ️ 产品已存在 ({Product.query.count()} 个)，跳过导入")
        
        # 创建示例博客文章
        if BlogPost.query.count() == 0:
            create_sample_posts()
        else:
            print(f"ℹ️ 博客文章已存在 ({BlogPost.query.count()} 篇)，跳过创建")

def import_products():
    """从JSON文件导入产品"""
    json_file = 'scraped_products.json'
    
    if not os.path.exists(json_file):
        print("⚠️ scraped_products.json 不存在，跳过产品导入")
        return
    
    with open(json_file, 'r', encoding='utf-8') as f:
        products_data = json.load(f)
    
    # 获取现有图片文件列表
    images_dir = 'static/images/products'
    existing_images = set()
    if os.path.exists(images_dir):
        existing_images = set(os.listdir(images_dir))
    
    count = 0
    seen_slugs = set()
    
    for item in products_data:
        # JSON中使用 title 而不是 name
        name = item.get('title') or item.get('name', '')
        if not name:
            name = f"Product {count + 1}"
        
        # 生成唯一的slug
        base_slug = item.get('slug') or slugify.slugify(name)
        slug = base_slug
        suffix = 1
        while slug in seen_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        seen_slugs.add(slug)
        
        # 查找图片文件：优先使用以slug命名的图片
        image_path = ''
        # 可能的图片扩展名
        for ext in ['.webp', '.jpg', '.png', '.jpeg']:
            img_name = f"{slug}{ext}"
            if img_name in existing_images:
                image_path = f"/static/images/products/{img_name}"
                break
        
        # 如果没有找到以slug命名的图片，尝试从JSON中的images数组获取
        if not image_path:
            images = item.get('images', [])
            if images and len(images) > 0:
                img_name = images[0].split('/')[-1]
                # 检查文件是否存在
                for ext in ['.webp', '.jpg', '.png', '.jpeg']:
                    if img_name in existing_images:
                        image_path = f"/static/images/products/{img_name}"
                        break
        
        product = Product(
            name=name,
            slug=slug,
            category=item.get('category', 'floor-scrubber'),
            description=item.get('description', ''),
            features=json.dumps(item.get('features', [])) if item.get('features') else None,
            specifications=json.dumps(item.get('specifications', {})) if item.get('specifications') else None,
            image=image_path,
            price=item.get('price', 0),
            featured=item.get('featured', False)
        )
        db.session.add(product)
        count += 1
    
    db.session.commit()
    print(f"✅ 成功导入 {count} 个产品")

def create_sample_posts():
    """创建示例博客文章"""
    admin = Admin.query.first()
    
    posts = [
        {
            'title': 'How to Choose the Right Industrial Floor Scrubber',
            'slug': 'how-to-choose-right-industrial-floor-scrubber',
            'excerpt': 'Learn how to select the perfect industrial floor scrubber for your facility.',
            'content': '''<h2>Introduction</h2>
<p>Choosing the right industrial floor scrubber is crucial for maintaining clean and safe work environments. In this comprehensive guide, we'll walk you through the key factors to consider.</p>

<h2>1. Assess Your Cleaning Needs</h2>
<p>Before making a purchase, evaluate your facility's specific requirements:</p>
<ul>
    <li>Total floor area to be cleaned</li>
    <li>Types of flooring surfaces</li>
    <li>Frequency of cleaning required</li>
    <li>Budget constraints</li>
</ul>

<h2>2. Choose the Right Type</h2>
<p>There are several types of floor scrubbers available:</p>
<ul>
    <li><strong>Walk-Behind Scrubbers</strong> - Ideal for small to medium areas</li>
    <li><strong>Ride-On Scrubbers</strong> - Best for large facilities</li>
    <li><strong>Compact Scrubbers</strong> - Perfect for tight spaces</li>
</ul>

<h2>3. Consider Key Features</h2>
<p>Look for features that enhance productivity:</p>
<ul>
    <li>Adjustable brush pressure</li>
    <li>Large solution and recovery tanks</li>
    <li>Long battery life</li>
    <li>Easy maintenance</li>
</ul>

<h2>Conclusion</h2>
<p>By carefully evaluating your needs and understanding the available options, you can select the perfect floor scrubber for your facility.</p>''',
            'category': 'tips',
            'status': 'published',
            'featured_image': '/static/images/products/industrial-ride-on-floor-scrubber.webp'
        },
        {
            'title': '5 Maintenance Tips for Floor Cleaning Equipment',
            'slug': '5-maintenance-tips-floor-cleaning-equipment',
            'excerpt': 'Essential maintenance tips to keep your floor cleaning equipment in top condition.',
            'content': '''<h2>Regular Maintenance is Key</h2>
<p>Proper maintenance extends the lifespan of your floor cleaning equipment and ensures optimal performance. Here are 5 essential tips:</p>

<h2>1. Clean After Each Use</h2>
<p>Always clean the brushes, squeegees, and tanks after each use. This prevents debris buildup and bacterial growth.</p>

<h2>2. Check Batteries Regularly</h2>
<p>For battery-powered equipment, check battery water levels and clean terminals regularly to ensure maximum runtime.</p>

<h2>3. Inspect Squeegees and Brushes</h2>
<p>Worn squeegees and brushes reduce cleaning efficiency. Replace them when you notice signs of wear.</p>

<h2>4. Use the Right Cleaning Solutions</h2>
<p>Always use manufacturer-recommended cleaning solutions to avoid damage to internal components.</p>

<h2>5. Schedule Professional Servicing</h2>
<p>Have your equipment professionally serviced at least once a year to catch potential issues early.</p>''',
            'category': 'tips',
            'status': 'published',
            'featured_image': '/static/images/products/auto-floor-scrubber-s-a450b.webp'
        },
        {
            'title': 'RONLON Expands Product Line with New Eco-Friendly Models',
            'slug': 'ronlon-expands-product-line-eco-friendly',
            'excerpt': 'RONLON introduces new eco-friendly floor cleaning equipment designed for sustainability.',
            'content': '''<h2>Sustainability Meets Performance</h2>
<p>RONLON is proud to announce the expansion of our product line with new eco-friendly floor cleaning equipment. These new models combine powerful cleaning performance with sustainable design.</p>

<h2>Key Features of Our Eco-Friendly Line</h2>
<ul>
    <li>Energy-efficient motors reduce power consumption by up to 30%</li>
    <li>Water recycling systems minimize water usage</li>
    <li>Biodegradable cleaning solution compatible</li>
    <li>Recyclable components and packaging</li>
</ul>

<h2>Our Commitment to the Environment</h2>
<p>At RONLON, we believe that industrial cleaning equipment can be both effective and environmentally responsible. Our new eco-friendly line represents our commitment to a sustainable future.</p>''',
            'category': 'news',
            'status': 'published',
            'featured_image': '/static/images/products/industrial-floor-sweeper-s-w600.webp'
        }
    ]
    
    for post_data in posts:
        post = BlogPost(
            title=post_data['title'],
            slug=post_data['slug'],
            excerpt=post_data['excerpt'],
            content=post_data['content'],
            category=post_data['category'],
            status=post_data['status'],
            featured_image=post_data.get('featured_image'),
            author_id=admin.id if admin else None
        )
        db.session.add(post)
    
    db.session.commit()
    print(f"✅ 创建 {len(posts)} 篇示例博客文章")

if __name__ == '__main__':
    init_database()
    print("\n🎉 数据库初始化完成！")
