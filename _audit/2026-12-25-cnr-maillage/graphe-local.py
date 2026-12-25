from pathlib import Path
from urllib.parse import urljoin, urlsplit
import re
import collections
import json
import sys

repo = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cnr-maillage-wt-20261225')
root = repo / 'client/public'
base = 'https://canalizador-norte-reparos.pt'
audit = json.load(open('/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json'))
pages = [x['url'] for x in audit['CNR_pages'] if x['status'] == 200 and not x['noindex']]
allnodes = [base + '/'] + pages
known = set(allnodes)


def norm(href, page):
    href = href.strip()
    if not href or href.startswith(('#', 'mailto:', 'tel:', 'javascript:')):
        return None
    parsed = urlsplit(urljoin(page, href))
    if parsed.netloc != urlsplit(base).netloc:
        return None
    path = re.sub(r'\.html$', '', parsed.path or '/')
    return base + (path.rstrip('/') if path != '/' else '/')


def file(url):
    if url == base + '/' and len(sys.argv) > 2:
        return Path(sys.argv[2])
    path = (urlsplit(url).path or '/').rstrip('/') or '/'
    name = '/index.html' if path == '/' else path + ('/index.html' if path == '/blog' else '.html')
    return root / name[1:]


def metrics(links):
    depth = {base + '/': 0}
    queue = collections.deque([base + '/'])
    while queue:
        page = queue.popleft()
        for target in links.get(page, ()):
            if target in known and target not in depth:
                depth[target] = depth[page] + 1
                queue.append(target)
    inbound = collections.Counter(target for targets in links.values() for target in targets)
    return {
        'orphans': sum(inbound[page] == 0 for page in pages),
        'unreachable': sum(page not in depth for page in pages),
        'gt3': sum(page not in depth or depth[page] > 3 for page in pages),
        'depth': dict(sorted(collections.Counter(depth.get(page, 'unreachable') for page in pages).items(), key=lambda item: str(item[0]))),
        'depths': depth,
        'inbound': inbound,
    }


graph = {}
for page in allnodes:
    html = file(page).read_text()
    body = html[html.find('<body'):] if '<body' in html else html
    body = re.sub(r'<script\b[^>]*>.*?</script>', '', body, flags=re.S | re.I)
    graph[page] = {
        target for match in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\']', body, re.I)
        if (target := norm(match.group(1), page)) and target != page and target in known
    }

maillage = json.load(open('/Users/admin/norte-concurrents-2026-12-25/maillage_4sites_20261225.json'))['CNR']
targets = set(maillage['orphans_urls']) | {page for page, value in maillage['deep_urls']}
targets = {norm('/blog', base) if urlsplit(page).path == '/blog/' else norm(urlsplit(page).path, base) for page in targets}
before = metrics(graph)
graph[base + '/'] |= targets | {base + '/blog/'}
after = metrics(graph)
bad_before = {page for page in targets if page not in before['depths'] or before['depths'][page] > 3 or before['inbound'][page] == 0}
improved = [page for page in pages if (page not in before['depths'] or before['depths'][page] > 3 or before['inbound'][page] == 0) and page in after['depths'] and after['depths'][page] <= 3 and after['inbound'][page] > 0]
print('LOCAL_SOURCE_BEFORE', len(pages), {key: value for key, value in before.items() if key not in ('depths', 'inbound')})
print('LOCAL_SOURCE_AFTER', len(pages), {key: value for key, value in after.items() if key not in ('depths', 'inbound')})
print('LINKED_TARGETS', len(targets), 'TARGETS_ALREADY_ORPHAN_OR_GT3', len(bad_before))
print('LOCAL_IMPROVEMENTS_GT3_OR_ORPHAN', len(improved))
for page in sorted(targets):
    print('SOURCE_OK' if file(page).exists() else 'MISSING', urlsplit(page).path)
