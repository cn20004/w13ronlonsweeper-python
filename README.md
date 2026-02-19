# Industrial Cleaning Website

A professional foreign trade independent website for industrial floor cleaning equipment (floor scrubbers and sweepers), built with Python Flask and SQLite.

## Features

- **Product Catalog**: Browse industrial floor scrubbers and sweepers
- **Product Details**: View detailed product specifications and features
- **Responsive Design**: Mobile-friendly interface
- **Contact Form**: Easy way for customers to get in touch
- **Search & Filter**: Filter products by category
- **Modern UI**: Clean, professional design with intuitive navigation

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Icons**: Font Awesome 6

## Project Structure

```
.
├── app.py                 # Main Flask application
├── models.py              # Database models and initialization
├── requirements.txt       # Python dependencies
├── .coze                  # Coze configuration file
├── .gitignore            # Git ignore file
├── README.md             # Project documentation
├── templates/            # HTML templates
│   ├── base.html        # Base template
│   ├── index.html       # Home page
│   ├── products.html    # Products listing page
│   ├── product_detail.html  # Product detail page
│   ├── about.html       # About page
│   ├── contact.html     # Contact page
│   ├── 404.html         # 404 error page
│   └── 500.html         # 500 error page
└── static/              # Static assets
    ├── css/
    │   └── style.css    # Main stylesheet
    ├── js/
    │   └── main.js      # Main JavaScript file
    └── images/          # Product images
        └── README.md    # Image guidelines
```

## Installation

1. Install Python 3.12 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### 推荐启动方式

```bash
# 方式1: 直接运行 Python
python app.py

# 方式2: 使用启动脚本
./start.sh
```

The application will start on `http://localhost:8009`

### ⚠️ 端口冲突解决

如果遇到 "Address already in use" 错误：

1. 确保使用正确端口 8009
2. 检查是否有其他程序占用端口
3. 查看 [PROJECT_RULES.md](./PROJECT_RULES.md) 了解端口规则

**注意**: 系统端口 9000 已被沙箱系统服务占用，本项目使用 8009 端口。

### Using Coze CLI
```bash
coze dev
```

## Database Initialization

The database is automatically initialized with sample products when you first run the application. The `init_db()` function in `models.py` creates the SQLite database and populates it with:

- 3 Floor Scrubbers
- 3 Floor Sweepers

## Customization

### Adding Products

Edit the `init_db()` function in `models.py` to add new products:

```python
new_product = Product(
    name='Product Name',
    slug='product-slug',
    category='floor-scrubber',  # or 'floor-sweeper'
    description='Product description',
    features='["Feature 1", "Feature 2", "Feature 3"]',
    specifications='{"key1": "value1", "key2": "value2"}',
    image='/images/product-image.jpg',
    price=9999.00,
    featured=True
)
db.session.add(new_product)
db.session.commit()
```

### Modifying Styles

Edit `static/css/style.css` to customize the appearance. The CSS uses CSS custom properties (variables) for easy theming.

### Adding Images

Place product images in `static/images/` directory. Refer to `static/images/README.md` for image guidelines.

## Features in Detail

### Product Categories

- **Floor Scrubbers**: Professional machines for deep cleaning and polishing
- **Floor Sweepers**: Powerful sweepers for debris removal and dust control

### Pages

1. **Home**: Hero section, features, product categories, featured products
2. **Products**: Filterable product listing with search functionality
3. **Product Detail**: Detailed product information with specifications
4. **About**: Company information, mission, values, and statistics
5. **Contact**: Contact form and company contact information
6. **Error Pages**: Custom 404 and 500 error pages

## Configuration

### Environment Variables

You can customize the following in `.env` file:

- `PORT`: Server port (default: 8009, **MUST be 8009**)
- `SECRET_KEY`: Flask secret key for session management
- `DATABASE_URL`: Database connection string

### Port Configuration

⚠️ **CRITICAL**: 本项目**所有环境统一使用 8009 端口**，禁止使用其他端口！

```python
# app.py - 固定端口配置
port = int(os.environ.get('PORT', 8009))
app.run(host='0.0.0.0', port=port, debug=True)
```

详细规则请查看 [PROJECT_RULES.md](./PROJECT_RULES.md)

## Deployment

### Production Checklist

1. Change `SECRET_KEY` in `app.py` to a strong, random value
2. Set `debug=False` in `app.run()`
3. Use a production-grade database (PostgreSQL, MySQL) instead of SQLite
4. Configure a production WSGI server (Gunicorn, uWSGI)
5. Enable HTTPS
6. Set up proper logging
7. Configure CDN for static assets

## Support

For technical support or inquiries, please contact:
- Email: info@industrialcleaning.com
- Phone: +1 (555) 123-4567

## License

Copyright © 2024 CleanPro Industrial Cleaning. All rights reserved.
