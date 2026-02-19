from flask import Flask, render_template, request, jsonify
from models import db, Product, init_db
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///industrial_cleaning.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Custom JSON filter for templates
@app.template_filter('from_json')
def from_json_filter(s):
    try:
        return json.loads(s)
    except:
        return []

# Routes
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
    # In a real application, you would save this to database or send email
    # For now, we just return success
    return jsonify({'success': True, 'message': 'Thank you for your message! We will contact you soon.'})

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        init_db(app)
    app.run(host='0.0.0.0', port=5000, debug=True)
