"""Search linhkien.cxtvn.com (CXT shop) and return [(name, retail price VND, url)].  usage: python3 cxt.py "W5500" ..."""
import html, re, sys, urllib.parse, urllib.request, json, os
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cxt_cache.json')
def search(q):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if q in cache: return cache[q]
    url = 'https://linhkien.cxtvn.com/tim-kiem.html?q=' + urllib.parse.quote(q)
    t = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'ignore')
    out = []
    for m in re.finditer(r'<div class="infoitem_lkpa">\s*<a href="([^"]+)"><h5>(.*?)</h5></a>(.*?)</div>', t, re.S):
        price = re.search(r'Bán lẻ:</span>\s*([\d,.]+)', m.group(3))
        out.append((html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip(),
                    int(price.group(1).replace(',', '').replace('.', '')) if price else None,
                    urllib.parse.urljoin('https://linhkien.cxtvn.com/', m.group(1))))
    cache[q] = out
    json.dump(cache, open(CACHE, 'w'), ensure_ascii=False, indent=0)
    return out
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print('==', q)
        for r in search(q)[:6]: print('  ', r)
