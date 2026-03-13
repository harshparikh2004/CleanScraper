import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

def crawl_url(url):
    start_time = time.time()
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Basic Metadata
        title = soup.title.string.strip() if soup.title else "Missing"
        meta_tag = soup.find('meta', attrs={'name': 'description'})
        meta_desc = meta_tag.get('content', 'Missing') if meta_tag else "Missing"
            
        # 2. Extract Images (For Accessibility Audit)
        images = []
        for img in soup.find_all('img'):
            src = img.get('src')
            if src:
                full_src = urljoin(url, src)
                images.append({'src': full_src, 'alt': img.get('alt', '')})

        # 3. Extract Internal Links (For Graph Topology)
        internal_links = set() 
        base_domain = urlparse(url).netloc
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_link = urljoin(url, href)
            parsed_link = urlparse(full_link)
            
            if parsed_link.netloc == base_domain and parsed_link.scheme in ['http', 'https']:
                clean_link = full_link.rstrip('/')
                if clean_link != url.rstrip('/'): 
                    internal_links.add(clean_link)

        # 4. NEW: Security Header Assessment
        security_headers = {
            "Strict-Transport-Security": False,
            "X-Frame-Options": False,
            "X-Content-Type-Options": False,
            "Content-Security-Policy": False
        }
        
        response_headers_lower = {k.lower(): v for k, v in response.headers.items()}
        for header in security_headers.keys():
            if header.lower() in response_headers_lower:
                security_headers[header] = True

        load_time = round(time.time() - start_time, 2)
        
        return {
            "status_code": response.status_code,
            "load_time": load_time,
            "title": title,
            "meta_desc": meta_desc,
            "images": images,
            "internal_links_count": len(internal_links),
            "found_links": list(internal_links)[:30],
            "security": security_headers
        }

    except Exception as e:
        return {"error": str(e)}