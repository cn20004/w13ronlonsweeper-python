from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from models import db, Product, Admin, ContactMessage, BlogPost, init_db
from functools import wraps
from datetime import datetime
import slugify
import os
import json
from dotenv import load_dotenv

# 加载环境变量 - override=True 强制覆盖系统环境变量，确保使用 .env 中的端口配置
load_dotenv(override=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'ronlon-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///industrial_cleaning.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Session configuration for better compatibility
app.config['SESSION_COOKIE_SECURE'] = False  # Allow HTTP in development
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Allow cross-site requests

db.init_app(app)

# Custom JSON filter for templates
@app.template_filter('from_json')
def from_json_filter(s):
    try:
        return json.loads(s)
    except:
        return []

# ==================== Frontend Routes ====================

@app.route('/')
def index():
    """Home page"""
    featured_products = Product.query.filter_by(featured=True).limit(3).all()
    return render_template('index.html', featured_products=featured_products)

@app.route('/products')
def products():
    """Products page"""
    category = request.args.get('category', 'all')
    if category == 'all':
        products = Product.query.all()
    else:
        products = Product.query.filter_by(category=category).all()
    return render_template('products.html', products=products, current_category=category)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter(
        Product.category == product.category,
        Product.id != product_id
    ).limit(4).all()
    return render_template('product_detail.html', product=product, related_products=related_products)

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

@app.route('/api/contact', methods=['POST'])
def contact_api():
    """Contact form submission API"""
    data = request.json
    try:
        message = ContactMessage(
            name=data.get('name'),
            email=data.get('email'),
            company=data.get('company'),
            phone=data.get('phone'),
            subject=data.get('subject'),
            message=data.get('message')
        )
        db.session.add(message)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Thank you for your message! We will contact you soon.'})
    except Exception as e:
        return jsonify({'success': False, 'message': 'Error saving message'}), 500

# ==================== Blog Routes ====================

@app.route('/blog')
def blog():
    """Blog listing page"""
    category = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 6
    
    query = BlogPost.query.filter_by(status='published')
    if category != 'all':
        query = query.filter_by(category=category)
    
    pagination = query.order_by(BlogPost.published_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('blog.html', 
                         posts=pagination.items,
                         pagination=pagination,
                         current_category=category)

@app.route('/blog/<slug>')
def blog_detail(slug):
    """Blog detail page"""
    post = BlogPost.query.filter_by(slug=slug, status='published').first_or_404()
    
    # Increment view count
    post.views += 1
    db.session.commit()
    
    # Get related posts
    related_posts = BlogPost.query.filter(
        BlogPost.category == post.category,
        BlogPost.id != post.id,
        BlogPost.status == 'published'
    ).order_by(BlogPost.published_at.desc()).limit(3).all()
    
    return render_template('blog_detail.html', post=post, related_posts=related_posts)

# ==================== Admin Authentication ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            # 直接返回登录页面而不是重定向
            return render_template('admin/login.html', 
                error_message="Please log in to access the admin panel.")
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session['admin_id'] = admin.id
            session['admin_username'] = admin.username
            session.permanent = True
            
            # 直接渲染 dashboard 而不是重定向（解决预览窗口 cookie 问题）
            products_count = Product.query.count()
            messages_count = ContactMessage.query.count()
            new_messages = ContactMessage.query.filter_by(status='new').count()
            featured_products = Product.query.filter_by(featured=True).count()
            blog_count = BlogPost.query.count()
            published_posts = BlogPost.query.filter_by(status='published').count()
            recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
            recent_posts = BlogPost.query.order_by(BlogPost.created_at.desc()).limit(3).all()
            
            return render_template('admin/dashboard.html',
                products_count=products_count,
                messages_count=messages_count,
                new_messages=new_messages,
                featured_products=featured_products,
                blog_count=blog_count,
                published_posts=published_posts,
                recent_messages=recent_messages,
                recent_posts=recent_posts,
                login_success=True)
        
        flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash('You have been logged out', 'success')
    return redirect(url_for('admin_login'))

# ==================== Admin Dashboard ====================

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    products_count = Product.query.count()
    messages_count = ContactMessage.query.count()
    new_messages = ContactMessage.query.filter_by(status='new').count()
    featured_products = Product.query.filter_by(featured=True).count()
    blog_count = BlogPost.query.count()
    published_posts = BlogPost.query.filter_by(status='published').count()
    
    recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
    recent_posts = BlogPost.query.order_by(BlogPost.created_at.desc()).limit(3).all()
    
    return render_template('admin/dashboard.html',
                         products_count=products_count,
                         messages_count=messages_count,
                         new_messages=new_messages,
                         featured_products=featured_products,
                         blog_count=blog_count,
                         published_posts=published_posts,
                         recent_messages=recent_messages,
                         recent_posts=recent_posts)

# ==================== Product Management ====================

@app.route('/admin/products')
@login_required
def admin_products():
    """Admin products list"""
    category = request.args.get('category', 'all')
    if category == 'all':
        products = Product.query.order_by(Product.created_at.desc()).all()
    else:
        products = Product.query.filter_by(category=category).order_by(Product.created_at.desc()).all()
    
    return render_template('admin/products.html', products=products, current_category=category)

@app.route('/admin/products/add', methods=['GET', 'POST'])
@login_required
def admin_product_add():
    """Add new product"""
    if request.method == 'POST':
        import slugify
        
        name = request.form.get('name')
        slug = slugify.slugify(name)
        
        # Handle features and specifications
        features = request.form.getlist('features')
        features_json = json.dumps([f for f in features if f.strip()])
        
        spec_keys = request.form.getlist('spec_key')
        spec_values = request.form.getlist('spec_value')
        specs = {k: v for k, v in zip(spec_keys, spec_values) if k.strip() and v.strip()}
        specs_json = json.dumps(specs)
        
        product = Product(
            name=name,
            slug=slug,
            category=request.form.get('category'),
            description=request.form.get('description'),
            features=features_json,
            specifications=specs_json,
            price=float(request.form.get('price', 0)),
            featured=request.form.get('featured') == 'on'
        )
        
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('admin/product_form.html', product=None)

@app.route('/admin/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def admin_product_edit(product_id):
    """Edit product"""
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        import slugify
        
        product.name = request.form.get('name')
        product.slug = slugify.slugify(product.name)
        product.category = request.form.get('category')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price', 0))
        product.featured = request.form.get('featured') == 'on'
        
        # Handle features
        features = request.form.getlist('features')
        product.features = json.dumps([f for f in features if f.strip()])
        
        # Handle specifications
        spec_keys = request.form.getlist('spec_key')
        spec_values = request.form.getlist('spec_value')
        specs = {k: v for k, v in zip(spec_keys, spec_values) if k.strip() and v.strip()}
        product.specifications = json.dumps(specs)
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('admin/product_form.html', product=product)

@app.route('/admin/products/delete/<int:product_id>', methods=['POST'])
@login_required
def admin_product_delete(product_id):
    """Delete product"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/products/toggle-featured/<int:product_id>', methods=['POST'])
@login_required
def admin_product_toggle_featured(product_id):
    """Toggle product featured status"""
    product = Product.query.get_or_404(product_id)
    product.featured = not product.featured
    db.session.commit()
    return jsonify({'success': True, 'featured': product.featured})

# ==================== Message Management ====================

@app.route('/admin/messages')
@login_required
def admin_messages():
    """Admin messages list"""
    status = request.args.get('status', 'all')
    if status == 'all':
        messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    else:
        messages = ContactMessage.query.filter_by(status=status).order_by(ContactMessage.created_at.desc()).all()
    
    return render_template('admin/messages.html', messages=messages, current_status=status)

@app.route('/admin/messages/view/<int:message_id>')
@login_required
def admin_message_view(message_id):
    """View message details"""
    message = ContactMessage.query.get_or_404(message_id)
    
    # Mark as read
    if message.status == 'new':
        message.status = 'read'
        db.session.commit()
    
    return render_template('admin/message_view.html', message=message)

@app.route('/admin/messages/update-status/<int:message_id>', methods=['POST'])
@login_required
def admin_message_update_status(message_id):
    """Update message status"""
    message = ContactMessage.query.get_or_404(message_id)
    new_status = request.json.get('status')
    
    if new_status in ['new', 'read', 'replied', 'archived']:
        message.status = new_status
        db.session.commit()
        return jsonify({'success': True})
    
    return jsonify({'success': False}), 400

@app.route('/admin/messages/delete/<int:message_id>', methods=['POST'])
@login_required
def admin_message_delete(message_id):
    """Delete message"""
    message = ContactMessage.query.get_or_404(message_id)
    db.session.delete(message)
    db.session.commit()
    flash('Message deleted successfully!', 'success')
    return redirect(url_for('admin_messages'))

# ==================== Blog Management ====================

@app.route('/admin/blog')
@login_required
def admin_blog():
    """Admin blog posts list"""
    status = request.args.get('status', 'all')
    if status == 'all':
        posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    else:
        posts = BlogPost.query.filter_by(status=status).order_by(BlogPost.created_at.desc()).all()
    
    return render_template('admin/blog.html', posts=posts, current_status=status)

@app.route('/admin/blog/add', methods=['GET', 'POST'])
@login_required
def admin_blog_add():
    """Add new blog post"""
    if request.method == 'POST':
        title = request.form.get('title')
        slug = slugify.slugify(title)
        status = request.form.get('status', 'draft')
        published_at = datetime.now() if status == 'published' else None
        
        post = BlogPost(
            title=title,
            slug=slug,
            content=request.form.get('content'),
            excerpt=request.form.get('excerpt'),
            category=request.form.get('category', 'general'),
            featured_image=request.form.get('featured_image'),
            status=status,
            author_id=session.get('admin_id'),
            published_at=published_at
        )
        
        db.session.add(post)
        db.session.commit()
        flash('Blog post created successfully!', 'success')
        return redirect(url_for('admin_blog'))
    
    return render_template('admin/blog_form.html', post=None)

@app.route('/admin/blog/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
def admin_blog_edit(post_id):
    """Edit blog post"""
    post = BlogPost.query.get_or_404(post_id)
    
    if request.method == 'POST':
        post.title = request.form.get('title')
        post.slug = slugify.slugify(post.title)
        post.content = request.form.get('content')
        post.excerpt = request.form.get('excerpt')
        post.category = request.form.get('category', 'general')
        post.featured_image = request.form.get('featured_image')
        
        new_status = request.form.get('status', 'draft')
        if new_status == 'published' and post.status != 'published':
            post.published_at = datetime.now()
        post.status = new_status
        
        db.session.commit()
        flash('Blog post updated successfully!', 'success')
        return redirect(url_for('admin_blog'))
    
    return render_template('admin/blog_form.html', post=post)

@app.route('/admin/blog/delete/<int:post_id>', methods=['POST'])
@login_required
def admin_blog_delete(post_id):
    """Delete blog post"""
    post = BlogPost.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Blog post deleted successfully!', 'success')
    return redirect(url_for('admin_blog'))

@app.route('/admin/blog/toggle-status/<int:post_id>', methods=['POST'])
@login_required
def admin_blog_toggle_status(post_id):
    """Toggle blog post publish status"""
    post = BlogPost.query.get_or_404(post_id)
    
    if post.status == 'published':
        post.status = 'draft'
        post.published_at = None
    else:
        post.status = 'published'
        post.published_at = datetime.now()
    
    db.session.commit()
    return jsonify({'success': True, 'status': post.status})

# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

# ==================== Initialize App ====================

if __name__ == '__main__':
    with app.app_context():
        init_db(app)
    # 端口固定为 8009，所有环境统一使用此端口
    # load_dotenv(override=True) 已加载 .env 中的 PORT=8009
    port = int(os.environ.get('PORT', 8009))
    # 二次确认：如果端口不是 8009，强制使用 8009
    if port != 8009:
        print(f"⚠️ 警告：检测到端口 {port}，强制修正为 8009")
        port = 8009
    print(f"\n{'='*50}")
    print(f"RONLON 服务启动")
    print(f"端口: {port}")
    print(f"访问地址: http://localhost:{port}")
    print(f"{'='*50}\n")
    app.run(host='0.0.0.0', port=port, debug=True)
