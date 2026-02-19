#!/usr/bin/env python3
"""
Import scraped products to database
"""
import json
import os
import requests
import sqlite3
import time
import re
import slugify

# Paths
JSON_FILE = '/workspace/projects/scraped_products.json'
DB_PATH = '/workspace/projects/instance/industrial_cleaning.db'
IMAGE_DIR = '/workspace/projects/static/images/products'
BASE_URL = "https://scrubbersweeper.com"

# Ensure image directory exists
os.makedirs(IMAGE_DIR, exist_ok=True)

def download_image(url, filename):
    """Download image from URL"""
    # Fix relative URLs
    if url.startswith('/'):
        url = BASE_URL + url
    
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            filepath = os.path.join(IMAGE_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return f'/images/products/{filename}'
    except Exception as e:
        print(f"    Error downloading {url}: {e}")
    return None

def generate_slug(title):
    """Generate unique slug from title"""
    base_slug = slugify.slugify(title, max_length=80)
    return base_slug

def main():
    # Load scraped products
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        products = json.load(f)
    
    print(f"Loaded {len(products)} products from JSON")
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    imported = 0
    skipped = 0
    
    for i, product in enumerate(products):
        print(f"\n[{i+1}/{len(products)}] Processing: {product['title'][:50]}...")
        
        # Generate slug
        slug = generate_slug(product['title'])
        
        # Check if product already exists
        cursor.execute("SELECT id FROM products WHERE slug = ?", (slug,))
        if cursor.fetchone():
            print(f"  Skipping (already exists)")
            skipped += 1
            continue
        
        # Download main image
        image_path = None
        if product['images']:
            img_url = product['images'][0]
            # Fix relative URL
            if img_url.startswith('/'):
                img_url = BASE_URL + img_url
            
            ext = '.jpg'
            if '.png' in img_url.lower():
                ext = '.png'
            elif '.webp' in img_url.lower():
                ext = '.webp'
            
            img_filename = f"{slug}{ext}"
            print(f"  Downloading image...")
            image_path = download_image(img_url, img_filename)
            if image_path:
                print(f"  ✓ Saved: {image_path}")
            time.sleep(0.3)
        
        # Prepare description
        description = product.get('description', '')
        if not description or len(description) < 20:
            description = f"Professional {product['title']}. High-quality industrial cleaning equipment from RONLON."
        
        # Prepare features
        features = product.get('features', [])
        if features:
            features_json = json.dumps(features)
        else:
            features_json = '[]'
        
        # Prepare specifications
        specs = product.get('specifications', {})
        if specs:
            specs_json = json.dumps(specs)
        else:
            specs_json = '{}'
        
        # Determine category
        category = product.get('category', 'floor-scrubber')
        if 'sweeper' in product['title'].lower() or 'sweeper' in slug:
            category = 'floor-sweeper'
        
        # Insert product
        try:
            cursor.execute("""
                INSERT INTO products (name, slug, category, description, features, specifications, image, price, featured, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """, (
                product['title'],
                slug,
                category,
                description,
                features_json,
                specs_json,
                image_path or '/images/placeholder.jpg',
                0,  # price - contact for quote
                0   # not featured by default
            ))
            conn.commit()
            imported += 1
            print(f"  ✓ Imported: {slug}")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            skipped += 1
    
    conn.close()
    
    print(f"\n=== Import Complete ===")
    print(f"Imported: {imported}")
    print(f"Skipped: {skipped}")
    print(f"Total processed: {len(products)}")

if __name__ == "__main__":
    main()
