#!/usr/bin/env python3
"""
Product scraper for scrubbersweeper.com
"""
import requests
import re
import json
import time
import os
from urllib.parse import urljoin
import slugify

BASE_URL = "https://scrubbersweeper.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_all_product_links():
    """Collect all product links from all pages"""
    all_links = set()
    page = 1
    
    while True:
        print(f"Fetching page {page}...")
        url = f"{BASE_URL}/products?page={page}" if page > 1 else f"{BASE_URL}/products"
        
        try:
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
        except Exception as e:
            print(f"Error fetching page {page}: {e}")
            break
        
        # Find product links
        links = re.findall(r'/products/([a-z0-9-]+)', response.text, re.IGNORECASE)
        new_links = set(links)
        
        # Filter out image links (ending with image extensions)
        valid_links = {l for l in new_links if not any(ext in l.lower() for ext in ['.jpg', '.png', '.gif', '.jpeg', '.webp'])}
        
        before_count = len(all_links)
        all_links.update(valid_links)
        after_count = len(all_links)
        
        print(f"  Found {len(valid_links)} links on this page, total unique: {after_count}")
        
        # Check if we got new products
        if after_count == before_count or len(valid_links) == 0:
            print("No new products found, stopping pagination")
            break
        
        page += 1
        time.sleep(0.5)
        
        if page > 10:  # Safety limit
            break
    
    return list(all_links)

def get_product_details(slug):
    """Fetch details for a single product"""
    url = f"{BASE_URL}/products/{slug}"
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
    except Exception as e:
        print(f"Error fetching product {slug}: {e}")
        return None
    
    html = response.text
    
    # Extract title
    title_match = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL | re.IGNORECASE)
    title = title_match.group(1).strip() if title_match else slug.replace('-', ' ').title()
    title = re.sub(r'<[^>]+>', '', title)  # Remove HTML tags
    
    # Extract description
    desc_match = re.search(r'<div[^>]*class="[^"]*prose[^"]*"[^>]*>(.*?)</div>', html, re.DOTALL | re.IGNORECASE)
    if not desc_match:
        desc_match = re.search(r'<div[^>]*class="[^"]*product-description[^"]*"[^>]*>(.*?)</div>', html, re.DOTALL | re.IGNORECASE)
    if not desc_match:
        # Try to find any paragraph content
        desc_match = re.search(r'<p[^>]*>(.*?)</p>', html, re.DOTALL | re.IGNORECASE)
    
    description = desc_match.group(1).strip() if desc_match else f"Professional industrial cleaning equipment - {title}"
    description = re.sub(r'<[^>]+>', ' ', description)  # Remove HTML tags
    description = re.sub(r'\s+', ' ', description).strip()
    description = description[:500] if len(description) > 500 else description
    
    # Extract image URLs
    img_urls = re.findall(r'https://scrubbersweeper\.com/static/images/[^"\'>\s]+\.(jpg|jpeg|png|webp|gif)', html, re.IGNORECASE)
    img_urls = [f"https://scrubbersweeper.com/static/images/{url}" if not url.startswith('http') else url for url in img_urls[:5]]
    
    # Also look for image src in different patterns
    all_imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html, re.IGNORECASE)
    product_imgs = [img for img in all_imgs if 'product' in img.lower() or 'scrubber' in img.lower() or 'sweeper' in img.lower() or 'ronlon' in img.lower()]
    all_imgs = list(set(img_urls + product_imgs))[:5]
    
    # Determine category
    if 'sweeper' in slug.lower() or 'sweeper' in title.lower():
        category = 'floor-sweeper'
    else:
        category = 'floor-scrubber'
    
    # Extract specifications if available
    specs = {}
    spec_matches = re.findall(r'<dt[^>]*>([^<]+)</dt>\s*<dd[^>]*>([^<]+)</dd>', html, re.DOTALL)
    for key, value in spec_matches:
        specs[key.strip()] = value.strip()
    
    # Extract features
    features = []
    li_matches = re.findall(r'<li[^>]*>(.*?)</li>', html, re.DOTALL)
    for li in li_matches[:6]:
        feature = re.sub(r'<[^>]+>', '', li).strip()
        if feature and len(feature) > 5 and len(feature) < 200:
            features.append(feature)
    
    return {
        'slug': slug,
        'title': title,
        'description': description,
        'category': category,
        'images': all_imgs,
        'features': features[:6],
        'specifications': specs,
        'source_url': url
    }

def main():
    print("=== Starting Product Scraper ===\n")
    
    # Step 1: Get all product links
    print("Step 1: Collecting product links...")
    all_slugs = get_all_product_links()
    print(f"Total unique products found: {len(all_slugs)}\n")
    
    # Step 2: Get details for each product
    print("Step 2: Fetching product details...")
    products = []
    
    for i, slug in enumerate(all_slugs):
        print(f"  [{i+1}/{len(all_slugs)}] Fetching {slug}...")
        details = get_product_details(slug)
        if details:
            products.append(details)
        time.sleep(0.3)
    
    print(f"\nSuccessfully scraped {len(products)} products")
    
    # Step 3: Save to JSON
    output_file = '/workspace/projects/scraped_products.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
    
    print(f"\nProducts saved to: {output_file}")
    
    # Print summary
    print("\n=== Summary ===")
    categories = {}
    for p in products:
        cat = p['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    for cat, count in categories.items():
        print(f"  {cat}: {count} products")
    
    return products

if __name__ == "__main__":
    main()
