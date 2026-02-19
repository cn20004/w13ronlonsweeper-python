from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class Admin(db.Model):
    """Admin user model"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Admin {self.username}>'

class Product(db.Model):
    """Product model for industrial cleaning equipment"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    features = db.Column(db.Text)
    specifications = db.Column(db.Text)
    image = db.Column(db.String(200))
    price = db.Column(db.Float)
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())
    
    def __repr__(self):
        return f'<Product {self.name}>'

class ContactMessage(db.Model):
    """Contact form messages"""
    __tablename__ = 'contact_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(200))
    phone = db.Column(db.String(50))
    subject = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='new')  # new, read, replied, archived
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    def __repr__(self):
        return f'<ContactMessage {self.name} - {self.subject}>'

def init_db(app):
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        if Admin.query.count() == 0:
            admin = Admin(
                username='admin',
                email='admin@cleanpro.com'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Created default admin: admin / admin123")
        
        # Check if products already exist
        if Product.query.count() > 0:
            db.session.commit()
            return
        
        # Sample products - Floor Scrubbers
        scrubber1 = Product(
            name='Industrial Walk-Behind Floor Scrubber X2000',
            slug='industrial-walk-behind-floor-scrubber-x2000',
            category='floor-scrubber',
            description='Professional-grade walk-behind floor scrubber designed for large commercial and industrial spaces. The X2000 delivers superior cleaning performance with its advanced cleaning system and ergonomic design.',
            features='["Cleaning width: 50cm", "Tank capacity: 60L", "Working speed: 4.5 km/h", "Battery life: 4-6 hours", "Brush motor: 550W", "Vacuum motor: 600W"]',
            specifications='{"voltage": "24V", "cleaning_efficiency": "1800 m²/h", "noise_level": "68 dB", "weight": "85 kg", "dimensions": "1200×650×1000mm"}',
            image='/images/scrubber-x2000.jpg',
            price=4999.00,
            featured=True
        )
        
        scrubber2 = Product(
            name='Ride-On Floor Scrubber Pro 3000',
            slug='ride-on-floor-scrubber-pro-3000',
            category='floor-scrubber',
            description='Heavy-duty ride-on floor scrubber built for maximum productivity in large industrial facilities. Features comfortable seating, intuitive controls, and exceptional cleaning power.',
            features='["Cleaning width: 75cm", "Tank capacity: 150L", "Working speed: 6 km/h", "Battery life: 6-8 hours", "Brush motor: 750W", "Vacuum motor: 1200W"]',
            specifications='{"voltage": "48V", "cleaning_efficiency": "3500 m²/h", "noise_level": "72 dB", "weight": "280 kg", "dimensions": "1800×950×1450mm"}',
            image='/images/scrubber-pro3000.jpg',
            price=12999.00,
            featured=True
        )
        
        scrubber3 = Product(
            name='Compact Floor Scrubber Mini 500',
            slug='compact-floor-scrubber-mini-500',
            category='floor-scrubber',
            description='Versatile compact floor scrubber perfect for narrow spaces and smaller commercial areas. Lightweight design with professional cleaning capabilities.',
            features='["Cleaning width: 35cm", "Tank capacity: 25L", "Working speed: 3.5 km/h", "Battery life: 3-4 hours", "Brush motor: 350W", "Vacuum motor: 400W"]',
            specifications='{"voltage": "12V", "cleaning_efficiency": "800 m²/h", "noise_level": "65 dB", "weight": "45 kg", "dimensions": "900×500×950mm"}',
            image='/images/scrubber-mini500.jpg',
            price=2499.00,
            featured=False
        )
        
        # Sample products - Floor Sweepers
        sweeper1 = Product(
            name='Industrial Floor Sweeper S2000',
            slug='industrial-floor-sweeper-s2000',
            category='floor-sweeper',
            description='Robust industrial floor sweeper designed for heavy-duty cleaning in factories, warehouses, and construction sites. Powerful suction and large debris capacity.',
            features='["Sweeping width: 80cm", "Dust tank: 100L", "Working speed: 5 km/h", "Battery life: 5-7 hours", "Side brush: 2×400W", "Main brush: 1200W"]',
            specifications='{"voltage": "48V", "cleaning_efficiency": "4000 m²/h", "noise_level": "75 dB", "weight": "320 kg", "dimensions": "1600×1000×1400mm"}',
            image='/images/sweeper-s2000.jpg',
            price=8999.00,
            featured=True
        )
        
        sweeper2 = Product(
            name='Ride-On Floor Sweeper Master 4000',
            slug='ride-on-floor-sweeper-master-4000',
            category='floor-sweeper',
            description='Premium ride-on sweeper with advanced dust filtration system. Ideal for dust-sensitive environments like food processing facilities and pharmaceutical plants.',
            features='["Sweeping width: 120cm", "Dust tank: 200L", "Working speed: 7 km/h", "Battery life: 8-10 hours", "Side brush: 2×600W", "Main brush: 1800W"]',
            specifications='{"voltage": "72V", "cleaning_efficiency": "8000 m²/h", "noise_level": "70 dB", "weight": "550 kg", "dimensions": "2200×1400×1600mm"}',
            image='/images/sweeper-master4000.jpg',
            price=19999.00,
            featured=True
        )
        
        sweeper3 = Product(
            name='Compact Floor Sweeper Compact 100',
            slug='compact-floor-sweeper-compact-100',
            category='floor-sweeper',
            description='Lightweight and maneuverable sweeper for retail stores, hospitals, and office buildings. Easy to operate and maintain.',
            features='["Sweeping width: 50cm", "Dust tank: 35L", "Working speed: 4 km/h", "Battery life: 4-5 hours", "Side brush: 300W", "Main brush: 500W"]',
            specifications='{"voltage": "24V", "cleaning_efficiency": "1500 m²/h", "noise_level": "68 dB", "weight": "85 kg", "dimensions": "1100×600×1100mm"}',
            image='/images/sweeper-compact100.jpg',
            price=3499.00,
            featured=False
        )
        
        # Add all products to database
        products = [scrubber1, scrubber2, scrubber3, sweeper1, sweeper2, sweeper3]
        for product in products:
            db.session.add(product)
        
        db.session.commit()
        print("Database initialized with sample products!")
