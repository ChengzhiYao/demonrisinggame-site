#!/usr/bin/env python3
"""Tell Bing (and other IndexNow engines) about every URL in the sitemap. Run after pushing a new post:
   python3 src/indexnow.py"""
import json, re, urllib.request, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = '6ec469da7b11ae46ba41190a25df3913'
urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'public', 'sitemap.xml')).read())
body = json.dumps({'host': 'demonrisinggame.com', 'key': KEY, 'keyLocation': f'https://demonrisinggame.com/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    print('IndexNow', urllib.request.urlopen(req, timeout=20).status, len(urls), 'urls')
except Exception as e:
    print('IndexNow failed (not critical):', e)
