# RONLON - Industrial Floor Cleaning Equipment

A professional foreign trade independent website for industrial floor cleaning equipment (floor scrubbers and sweepers), built with Python Flask and SQLite.

## Website Screenshots

### Homepage
![Homepage](assets/image.png)

---

## Features

- **Product Catalog**: Browse industrial floor scrubbers and sweepers with pagination
- **Product Details**: View detailed product specifications, features, and related products
- **Responsive Design**: Mobile-friendly interface with modern UI
- **Contact Form**: Easy way for customers to submit inquiries
- **Admin Panel**: Complete backend management system
  - Product Management (Add/Edit/Delete)
  - Blog Management
  - Message Management
  - Admin User Management
- **Blog System**: News and tips articles
- **Search & Filter**: Filter products by category
- **SEO Friendly**: Clean URLs and meta tags

## Tech Stack

- **Backend**: Python Flask 3.0
- **Database**: SQLite (Flask-SQLAlchemy)
- **Frontend**: HTML5, CSS3, JavaScript
- **Icons**: Font Awesome 6.4.0
- **Deployment**: Gunicorn + Nginx
- **SSL**: Let's Encrypt

## Project Structure

```
.
├── app.py                 # Main Flask application
├── models.py              # Database models
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── gunicorn.conf.py       # Gunicorn configuration
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── products.html     # Products listing page
│   ├── product_detail.html  # Product detail page
│   ├── about.html        # About page
│   ├── contact.html      # Contact page
│   ├── blog.html         # Blog listing page
│   ├── blog_detail.html  # Blog detail page
│   └── admin/            # Admin panel templates
└── static/               # Static assets
    ├── css/
    │   ├── style.css     # Main stylesheet
    │   └── admin.css     # Admin panel stylesheet
    ├── js/
    │   ├── main.js       # Main JavaScript file
    │   └── admin.js      # Admin panel JavaScript
    └── images/           # Product images and hero image
```

## Installation

1. Install Python 3.12 or higher
2. Clone the repository:
```bash
git clone https://gitee.com/cn20004/w13ronlonsweeper-python.git
cd w13ronlonsweeper-python
```
3. Create virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Running the Application

### Development
```bash
python app.py
```

The application will start on `http://localhost:5000`

### Production (with Gunicorn)
```bash
gunicorn -c gunicorn.conf.py app:app
```

## Database Initialization

Run the initialization script to create database and import products:

```bash
python init_db.py
```

This will:
- Create database tables
- Create default admin user (admin / admin123)
- Import products from scraped_products.json
- Create sample blog posts

## Admin Panel

Access the admin panel at `/admin/login`

Default credentials:
- **Username**: admin
- **Password**: admin123

### Admin Features
- Dashboard with statistics
- Product management (CRUD operations)
- Blog post management
- Contact message management
- Admin user management

## Deployment

### Server Requirements
- Ubuntu 24.04 LTS
- Python 3.12+
- Nginx
- SSL Certificate (Let's Encrypt)

### Nginx Configuration
The application uses Nginx as reverse proxy:
- HTTP (80) → Redirects to HTTPS
- HTTPS (443) → Proxies to Gunicorn (8009)
- Gunicorn runs on 127.0.0.1:8009

### Service Management
```bash
# Start/Stop/Restart service
sudo systemctl start w13-ronlonsweeper
sudo systemctl stop w13-ronlonsweeper
sudo systemctl restart w13-ronlonsweeper

# Check status
sudo systemctl status w13-ronlonsweeper
```

## Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key for session management

### Cloudflare
- API configuration stored in `.cloudflare` file
- Used for cache purging and DNS management

## Live Website

- **URL**: https://www.ronlonsweeper.com
- **Admin**: https://www.ronlonsweeper.com/admin/login

## Support

For technical support or inquiries:
- **Email**: sales@ronlon.com
- **Phone**: +86 180 6663 3292

## License

Copyright © 2024 RONLON Industrial Cleaning Equipment. All rights reserved.
