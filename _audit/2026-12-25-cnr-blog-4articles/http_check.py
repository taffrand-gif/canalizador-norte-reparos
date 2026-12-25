#!/usr/bin/env python3
"""Finite local HTTP check; no remote calls or contact-form submissions."""
import argparse
import json
import threading
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import check_articles as checks

class LinkParser(checks.HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True)
  self.hrefs = []
 def handle_starttag(self, tag, attrs):
  if tag == 'a':
   href = dict(attrs).get('href')
   if href: self.hrefs.append(href)

class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  path = urlparse(self.path).path
  if path == '/': rel = 'client/public/index.html'
  elif path in {'/blog', '/blog/'}: rel = 'client/public/blog/index.html'
  elif Path(path).suffix: rel = 'client/public/' + path.lstrip('/')
  else: rel = 'client/public/' + path.lstrip('/') + '.html'
  target = (self.directory / rel).resolve()
  if not target.is_relative_to(self.directory.resolve()) or not target.is_file():
   self.send_error(404); return
  content = target.read_bytes()
  self.send_response(200)
  if target.suffix == '.css': self.send_header('Content-Type', 'text/css; charset=utf-8')
  else: self.send_header('Content-Type', 'text/html; charset=utf-8')
  self.send_header('Content-Length', str(len(content)))
  self.end_headers(); self.wfile.write(content)
 def log_message(self, fmt, *args): pass

def main():
 parser = argparse.ArgumentParser(); parser.add_argument('--repo', default='.'); args = parser.parse_args()
 root = Path(args.repo).resolve(); handler = lambda *a, **kw: Handler(*a, directory=str(root), **kw)
 server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
 thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
 rows = []
 try:
  for slug in checks.SLUGS:
   canonical = f'/blog/{slug}'
   text = (root / 'client/public/blog' / (slug + '.html')).read_text()
   hrefs = set()
   parser = LinkParser(); parser.feed(text)
   for attr in parser.hrefs:
    parsed = urlparse(attr)
    if parsed.scheme or parsed.netloc: continue
    hrefs.add(parsed.path)
   for href in sorted(hrefs | {canonical}):
    url = f'http://127.0.0.1:{server.server_port}{href}'
    with urllib.request.urlopen(url, timeout=5) as response:
     if response.status != 200: raise RuntimeError(f'{url} status={response.status}')
     rows.append({'url': url, 'status': response.status, 'bytes': len(response.read())})
  print(f'HTTP_LOCAL_PASS={len(rows)}/{len(rows)} status=200 loopback=127.0.0.1 routes=static+extensionless+blog+canonical_html')
  print(json.dumps(rows, indent=2, ensure_ascii=False))
 finally:
  server.shutdown(); server.server_close(); thread.join(timeout=5)

if __name__ == '__main__': main()
