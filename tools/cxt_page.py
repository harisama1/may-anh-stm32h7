"""Read one linhkien.cxtvn.com product page -> dict (cached in tools/cxt_page_cache.json; delete it to refresh).
  name, sku (Mã lưu trữ), stock (Kho hàng, in selling units), tiers [(qty, VND per selling unit)], unit (Dây / Con / Cái ...),
  kind (Loại hàng: Chính hãng / TQ sản xuất), brand, updated, sold, variants [(label, url)] (value links on range pages)
usage: python3 tools/cxt_page.py URL"""
import html, json, os, re, sys, time, urllib.request, urllib.parse
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cxt_page_cache.json')
BASE = 'https://linhkien.cxtvn.com/'

def _get(url):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'ignore')
        except Exception:
            if k == 2: raise
            time.sleep(2)

def page(url):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if url in cache: return cache[url]
    t = _get(url)
    s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' | ', t)))
    g = lambda rx: (re.search(rx, s) or [None, ''])[1].strip(' |')
    d = dict(url=url, name=g(r'CXT – Từ ý tưởng đến sản phẩm - (.*?) \|'), sku=g(r'Mã lưu trữ: \|\s*([^|]*)'),
             stock=g(r'Kho hàng: \|\s*([^|]*)'), kind=g(r'Loại hàng: \|[\s|]*([^|]*)'), brand=g(r'Thương hiệu: \|\s*([^|]*)'),
             updated=g(r'Cập nhập: ([\d-]+)'), sold=g(r'Đã bán: ([\d,]+)'))
    s = s.split('Sản phẩm liên quan')[0]
    m = re.search(r'Số lượng ([|\s\d+]+?) Giá / (\w+) ([|\s\d,]+)', s)
    if m:
        qs = [int(x) for x in re.findall(r'(\d+)\+', m.group(1))]
        ps = [int(x.replace(',', '')) for x in re.findall(r'[\d,]+', m.group(3))]
        d['tiers'] = list(zip(qs, ps)); d['unit'] = m.group(2)
    else:
        p = re.search(r'Bán lẻ:\s*\|?\s*([\d,]+)', s); d['tiers'] = [(1, int(p.group(1).replace(',', '')))] if p else []; d['unit'] = ''
    # range pages list one link per value ("49.9R", "10nF", "5A" ...) under the product title
    head = t.split('Sản phẩm liên quan')[0]
    d['variants'] = [(html.unescape(l).strip(), urllib.parse.urljoin(BASE, h)) for h, l in
                     re.findall(r'<a[^>]+href="([^"]+\.html)"[^>]*>\s*([^<]{1,30}?)\s*</a>', head)
                     if re.search(r'\d', l) and not re.search(r'^\d+$|xx', l.strip())]
    try: d['stock'] = int(d['stock'].replace(',', ''))
    except ValueError: d['stock'] = None
    cache[url] = d; json.dump(cache, open(CACHE, 'w'), ensure_ascii=False, indent=0)
    return d

if __name__ == '__main__':
    for u in sys.argv[1:]:
        d = page(u); v = d.pop('variants'); print(json.dumps(d, ensure_ascii=False, indent=1)); print('variants:', [x[0] for x in v])
