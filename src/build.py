#!/usr/bin/env python3
"""Многостраничный сайт «ВетРассВет» (превью). python3 -I src/build.py  → site/"""
import json, os, re, sys, html
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import *
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'site')
BASE = '/vetrassvet-v2/'   # путь превью на GitHub Pages
VER = date.today().strftime('%Y%m%d') + '1'
esc = html.escape
PROD = 'https://vetrassvet.ru'
PHONE = '+7 (991) 300-50-17'; TEL = 'tel:+79913005017'
PHONE2 = '+7 (495) 198-02-32'; TEL2 = 'tel:+74951980232'
ADDR = 'г. Жуковский, ул. Гудкова, 17А'
ROUTE = 'https://yandex.ru/maps/org/199339586386/'
REVIEWS_URL = 'https://yandex.ru/maps/org/199339586386/reviews/'
MAP = 'https://yandex.ru/map-widget/v1/?ll=38.087436%2C55.598624&z=17&pt=38.087436,55.598624,pm2rdm'

# ------------------------------------------------------------------ прайс
raw = json.load(open(os.path.join(R, 'price.json')))
def fmt_num(n):
    s = f'{n:,}'.replace(',', ' '); return s
def clean_price(v):
    v = v.strip()
    if v.lower() == 'бесплатно': return 'бесплатно'
    if 'кг' in v or '/' in v: return v.replace('руб', '₽').replace(' ₽', ' ₽')
    t = v.replace('руб.', '').replace('руб', '').strip()
    k = 1
    if 'тыс' in t:
        t = t.replace('тыс', '').strip(); k = 1000
    frm = t.startswith('от ')
    if frm: t = t[3:]
    parts = [p.strip() for p in re.split(r'\s*-\s*', t)]
    nums = []
    for p in parts:
        p2 = p.replace(',', '.')
        if re.fullmatch(r'\d{1,3}( \d{3})*', p) or re.fullmatch(r'\d{1,6}', p): n = int(p.replace(' ', ''))
        elif re.fullmatch(r'\d+\.\d+', p2): n = float(p2)
        else: return None
        nums.append(n)
    if k == 1000:
        nums = [int(n * 1000) if n < 1000 else int(n) for n in nums]
    s = '–'.join(fmt_num(int(n)) for n in nums) + ' ₽'
    return ('от ' if frm else '') + s
GROUPS = {}   # id -> (title, rows[(name, price|None)])
ORDERG = []
def addg(gid, title, rows):
    GROUPS[gid] = (title, [(n, clean_price(p)) for n, p in rows]); ORDERG.append(gid)
T = [t for t, r in raw]; Rw = [r for t, r in raw]
addg('priem', 'Приём в клинике', Rw[0])
addg('vakc', 'Вакцинация', Rw[1])
addg('chip', 'Чипирование', Rw[2])
addg('cat-ster', 'Стерилизация, кастрация, кесарево кошек', Rw[3])
addg('dog-ster', 'Стерилизация, кастрация, кесарево собак', Rw[5])
addg('shov', 'Косметический шов', Rw[6])
addg('stom', 'Стоматология', Rw[7])
addg('proc1', 'Процедуры (с учётом расходных материалов)', Rw[8])
addg('proc2', 'Процедуры (без учёта препаратов и расходных материалов)', Rw[9])
addg('oxy', 'Оксигенотерапия', Rw[10])
addg('diag', 'Рентген и эндоскопия', Rw[11])
addg('uzi', 'Ультразвуковая диагностика (УЗИ)', Rw[12])
base13 = [x for x in Rw[13] if ' · ' not in x[0]]
cardio = [(a.split(' · ', 1)[1], b) for a, b in Rw[13] if a.startswith('Кардиология · ')]
uro = [(a.split(' · ', 1)[1], b) for a, b in Rw[13] if a.startswith('Урология')]
addg('uzi-proc', 'Процедуры под контролем УЗИ', base13)
addg('cardio', 'Кардиология', cardio)
addg('uro', 'Урология и нефрология', uro)
gs = []; pref = ''
for a, b in Rw[14]:
    if a.startswith('Мастэктомия собаки унилатеральная'):
        pref = 'Мастэктомия собаки унилатеральная (одна гряда), '; a = a.replace('по весу: ', '')
    elif pref and re.match(r'^(\d|От )', a): a = pref + a[0].lower() + a[1:]
    gs.append((a, b))
addg('gen-surg', 'Общая хирургия', gs)
addg('cav-surg', 'Полостная хирургия', Rw[15])
addg('trauma', 'Травматология и ортопедия', [x for x in Rw[16] if not x[0].startswith(('Эвтаназия', 'Кремация'))])
addg('asa', 'Анестезиологическое сопровождение (шкала ASA)', Rw[18])
addg('euth', 'Эвтаназия и кремация', [x for x in Rw[16] if x[0].startswith(('Эвтаназия', 'Кремация'))] + [('Индивидуальная кремация · ' + a, b) for a, b in Rw[17]])
addg('vypiska', 'Выписка', Rw[19])
GROUPS['dog-castr'] = ('Кастрация собак', [r for r in GROUPS['dog-ster'][1] if r[0].startswith('Кастрация')])
IDX = {0: 'priem', 1: 'vakc', 2: 'chip', 3: 'cat-ster', 5: 'dog-ster', 6: 'shov', 7: 'stom', 8: 'proc1', 9: 'proc2', 10: 'oxy',
       11: 'diag', 12: 'uzi', 13: 'uzi-proc', 14: 'gen-surg', 15: 'cav-surg', 16: 'trauma', 18: 'asa', 19: 'vypiska'}
PCATS = {'Приём': ['priem'], 'Профилактика': ['vakc', 'chip', 'stom'], 'Хирургия': ['cat-ster', 'dog-ster', 'shov', 'gen-surg', 'cav-surg', 'trauma', 'asa'],
         'Диагностика': ['diag', 'uzi', 'uzi-proc', 'cardio'], 'Процедуры': ['proc1', 'proc2', 'oxy', 'uro'], 'Прочее': ['euth', 'vypiska']}
CAT_OF = {g: c for c, l in PCATS.items() for g in l}
TOTAL = sum(len(GROUPS[g][1]) for g in ORDERG)
def ptable(gid, caption=True):
    t, rows = GROUPS[gid]
    tr = ''; pre = None
    for n, p in rows:
        cur, name = (n.split(' · ', 1) if ' · ' in n else (None, n))
        if cur != pre:
            if cur: tr += f'<tr class="sub"><th colspan="2" scope="rowgroup">{esc(cur)}</th></tr>'
            pre = cur
        val = esc(p) if p else f'<a href="{TEL}">Уточнить</a>'
        tr += f'<tr{f" data-pre=\"{esc(cur)}\"" if cur else ""}><th scope="row">{esc(name[0].upper() + name[1:])}</th><td>{val}</td></tr>'
    cap = f'<caption>{esc(t)}</caption>' if caption else ''
    return f'<table class="ptable">{cap}<tbody>{tr}</tbody></table>'

# ------------------------------------------------------------------ шаблоны
NAME = {'': 'Главная', 'services': 'Услуги', 'price': 'Цены', 'specialists': 'Специалисты', 'review': 'Отзывы', 'promotions': 'Акции',
        'contacts': 'Контакты', 'privacy-police': 'Политика конфиденциальности'}
for s, p in PAGES.items(): NAME[s] = p['h1']
DIRS = {d[0]: d for d in DIRECTIONS}
MARK = open(os.path.join(R, 'orig-img/mark.svg')).read().replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)
ICON = {
 'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 3.5h3.2l1.6 4.2-2 1.3a11 11 0 0 0 7.2 7.2l1.3-2 4.2 1.6V19a1.6 1.6 0 0 1-1.7 1.6A16.4 16.4 0 0 1 3.4 5.2 1.6 1.6 0 0 1 5 3.5Z"/></svg>',
 'route': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21Z"/><circle cx="12" cy="10" r="2.4"/></svg>',
 'list': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/></svg>',
 'search': '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/></svg>',
 'down': '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5"/></svg>',
}
def wordmark(sub='ветеринарный центр'):
    return f'<span class="logo__txt"><b class="wm"><span>Вет</span><span class="wm__o">Расс</span><span>Вет</span></b><small>{sub}</small></span>'
def logo(r, cls='logo'):
    return f'<a class="{cls}" href="{r or "./"}" aria-label="ВетРассВет — на главную"><span class="logo__mark">{MARK}</span>{wordmark()}</a>'

def head(title, desc, slug, extra_ld=None):
    r = '../' * (slug.count('/') + 1) if slug else ''
    canon = PROD + ('/' + slug if slug else '/')
    ld = f'<script type="application/ld+json">{json.dumps(extra_ld, ensure_ascii=False, separators=(",", ":"))}</script>' if extra_ld else ''
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<!-- Превью редизайна на GitHub Pages: закрыто от индексации. На боевом домене заменить на index,follow. -->
<meta name="robots" content="noindex,nofollow">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#082418">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_RU"><meta property="og:site_name" content="ВетРассВет">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{PROD}/assets/img/og-cover.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{r}site.webmanifest">
<link rel="preload" href="{r}assets/fonts/manrope-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/styles.css?v={VER}">
{ld}
</head>
'''

NAV = [('Услуги', 'services'), ('Цены', 'price'), ('Специалисты', 'specialists'), ('Отзывы', 'review'), ('Акции', 'promotions'), ('Контакты', 'contacts')]
def header(slug):
    r = '../' * (slug.count('/') + 1) if slug else ''
    sec = slug.split('/')[0]
    cur = lambda s: ' aria-current="page"' if s == slug else (' class="is-sec"' if (s == 'services' and (sec in DIRS or sec in PAGES or slug.startswith('services'))) and s != slug else '')
    drop = ''.join(f'<a href="{r}{d[0]}/">{d[1]}</a>' for d in DIRECTIONS) + f'<a href="{r}grooming/">Груминг</a><a class="nav__all" href="{r}services/">Все услуги →</a>'
    links = ''
    for t, s in NAV:
        if s == 'services':
            links += f'<div class="nav__dd"><a href="{r}services/"{cur(s)}>{t}{ICON["down"]}</a><div class="nav__menu">{drop}</div></div>'
        else:
            links += f'<a href="{r}{s}/"{cur(s)}>{t}</a>'
    mlinks = ''.join(f'<a href="{r}{s}/">{t}</a>' for t, s in NAV)
    msvc = ''.join(f'<a href="{r}{d[0]}/">{d[1]}</a>' for d in DIRECTIONS)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="hdr">
 <div class="hdr__in">
  {logo(r)}
  <nav class="nav" aria-label="Основная навигация">{links}</nav>
  <div class="hdr__cta">
   <span class="live"><i></i>Круглосуточно</span>
   <a class="hdr__phone" href="{TEL}">{PHONE}</a>
   <a class="btn btn--sm" href="{TEL}">{ICON["phone"]}<span>Позвонить</span></a>
  </div>
  <button class="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="mmenu"><span></span><span></span></button>
 </div>
</header>
<nav class="mmenu" id="mmenu" aria-label="Мобильное меню"><div class="mmenu__main">{mlinks}</div><div class="mmenu__svc"><p>Направления</p>{msvc}</div><a class="mmenu__call" href="{TEL}">{PHONE}</a></nav>
'''

def footer(slug):
    r = '../' * (slug.count('/') + 1) if slug else ''
    svc = ''.join(f'<li><a href="{r}{d[0]}/">{d[1]}</a></li>' for d in DIRECTIONS)
    return f'''<footer class="ftr">
 <div class="wrap">
  <div class="ftr__grid">
   <div class="ftr__brand">{logo(r)}
    <p>{ADDR}<br><a href="{TEL}">{PHONE}</a><br><a href="{TEL2}">{PHONE2}</a><br>Круглосуточно, без выходных</p></div>
   <div><h3>Направления</h3><ul>{svc}</ul></div>
   <div><h3>Клиника</h3><ul><li><a href="{r}services/">Все услуги</a></li><li><a href="{r}price/">Цены</a></li><li><a href="{r}specialists/">Специалисты</a></li><li><a href="{r}review/">Отзывы</a></li><li><a href="{r}promotions/">Акции</a></li><li><a href="{r}contacts/">Контакты</a></li></ul></div>
   <div><h3>Владельцам</h3><ul><li><a href="{r}preparation-for-analyzes/">Подготовка к анализам</a></li><li><a href="{r}preparation-for-ultrasound/">Подготовка к УЗИ</a></li><li><a href="{r}grooming/">Груминг</a></li><li><a href="{ROUTE}" target="_blank" rel="noopener">Мы на Яндекс Картах</a></li><li><a href="{r}privacy-police/">Политика конфиденциальности</a></li></ul></div>
  </div>
  <div class="ftr__bottom"><span>© {date.today().year} Ветеринарный центр «ВетРассВет». Цены — по данным vetrassvet.ru, точную стоимость уточняйте у администратора.</span><span>Превью редизайна</span></div>
 </div>
</footer>
<nav class="mbar" aria-label="Быстрые действия">
 <a href="{TEL}">{ICON["phone"]}Позвонить</a>
 <a href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}Маршрут</a>
 <a href="{r}price/">{ICON["list"]}Цены</a>
</nav>
<script src="{r}assets/app.js?v={VER}" defer></script>
</body>
</html>
'''

CLINIC_ID = PROD + '/#clinic'
def clinic_ld():
    return {'@type': 'VeterinaryCare', '@id': CLINIC_ID, 'name': 'ВетРассВет', 'url': PROD + '/', 'logo': PROD + '/assets/icon.svg',
            'telephone': ['+79913005017', '+74951980232'], 'openingHours': 'Mo-Su 00:00-23:59',
            'address': {'@type': 'PostalAddress', 'addressCountry': 'RU', 'addressRegion': 'Московская область', 'addressLocality': 'Жуковский', 'streetAddress': 'ул. Гудкова, 17А'},
            'geo': {'@type': 'GeoCoordinates', 'latitude': 55.598624, 'longitude': 38.087436}, 'hasMap': ROUTE}
def crumbs_of(slug):
    out = [('', 'Главная')]
    p = PAGES.get(slug, {})
    chain = []
    s = p.get('parent')
    while s:
        chain.insert(0, s); s = PAGES.get(s, {}).get('parent')
    if slug in PAGES or slug in DIRS:
        top = chain[0] if chain else slug
        if top in DIRS or top in PAGES: out.append(('services', 'Услуги'))
    for c in chain: out.append((c, NAME[c]))
    out.append((slug, NAME[slug]))
    return out
def crumbs_html(slug):
    r = '../' * (slug.count('/') + 1)
    cs = crumbs_of(slug)
    return '<nav class="crumbs" aria-label="Хлебные крошки">' + ' <span>/</span> '.join(
        (f'<a href="{r}{s + "/" if s else ""}">{esc(n)}</a>' if i < len(cs) - 1 else f'<span aria-current="page">{esc(n)}</span>') for i, (s, n) in enumerate(cs)) + '</nav>'
def bc_ld(slug):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': PROD + ('/' + s if s else '/')} for i, (s, n) in enumerate(crumbs_of(slug))]}

def pic(key, r, cls='', sizes='(max-width:900px) 100vw, 50vw', lazy=True, alt=None):
    fn, a = PHOTOS[key]
    return (f'<img class="{cls}" src="{r}assets/img/p-{key}-s.webp" srcset="{r}assets/img/p-{key}-s.webp 720w, {r}assets/img/p-{key}.webp 1400w" '
            f'sizes="{sizes}" alt="{esc(alt if alt is not None else a)}"{" loading=\"lazy\"" if lazy else " fetchpriority=\"high\""} decoding="async">')

def render_blocks(blocks, r):
    out = ''
    for b in blocks:
        k = b[0]
        if k == 'h2': out += f'<h2 id="{slugify(b[1])}">{b[1]}</h2>'
        elif k == 'h3': out += f'<h3>{b[1]}</h3>'
        elif k == 'p': out += f'<p>{b[1]}</p>'
        elif k in ('ul', 'ol'): out += f'<{k}>' + ''.join(f'<li>{x}</li>' for x in b[1]) + f'</{k}>'
        elif k == 'img': out += f'<figure class="prose__fig">{pic(b[1], r, sizes="(max-width:900px) 100vw, 720px")}<figcaption>{esc(b[2])}</figcaption></figure>'
        elif k == 'links': out += '<p class="prose__links">' + ''.join(f'<a class="link-arrow" href="{r}{s}/">{esc(t)} <span>→</span></a>' for s, t in b[1]) + '</p>'
    return out
TR = str.maketrans({'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'h','ц':'c','ч':'ch','ш':'sh','щ':'sch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'})
def slugify(t): return re.sub('-+', '-', re.sub('[^a-z0-9]+', '-', re.sub('<[^>]+>', '', t).lower().translate(TR))).strip('-')[:48]

def write(p, s):
    fp = os.path.join(OUT, p); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(s)

def cta_band(r):
    return f'''<section class="cta-band"><div class="wrap cta-band__in">
 <div><p class="eyebrow">Круглосуточно</p><h2>Питомцу нужна помощь? <em>Позвоните.</em></h2><p>Администратор подскажет ближайшее время приёма и как подготовиться. {ADDR}.</p></div>
 <div class="cta-band__act"><a class="btn" href="{TEL}">{ICON["phone"]}<span>{PHONE}</span></a><a class="btn btn--ghost" href="{TEL2}">{ICON["phone"]}<span>{PHONE2}</span></a><a class="btn btn--ghost" href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}<span>Построить маршрут</span></a></div>
</div></section>'''

def page_hero(slug, h1, lead, photo, r, actions=True, extra=''):
    media = f'<figure class="ph__media" data-reveal>{pic(photo, r, sizes="(max-width:900px) 100vw, 44vw", lazy=False)}</figure>' if photo else ''
    act = f'<div class="hero__actions"><a class="btn" href="{TEL}">{ICON["phone"]}<span>Записаться по телефону</span></a><a class="btn btn--ghost" href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}<span>Как добраться</span></a></div>' if actions else ''
    return f'''<section class="ph{' ph--media' if photo else ''}"><div class="wrap ph__grid">
 <div class="ph__text">{crumbs_html(slug)}<h1>{h1}</h1><p class="ph__lead">{lead}</p>{extra}{act}</div>{media}
</div></section>'''

# ------------------------------------------------------------------ страницы услуг
def build_service(slug):
    p = PAGES[slug]; r = '../' * (slug.count('/') + 1)
    gids = [IDX[x] if isinstance(x, int) else x for x in p['prices']]
    toc = [b[1] for b in p['body'] if b[0] == 'h2']
    prices = ''
    if gids:
        prices = f'''<section class="svc-prices" id="prices" aria-labelledby="prices-h"><h2 id="prices-h">Цены</h2>{''.join(ptable(g) for g in gids)}
<p class="prices__note">Цены перенесены с vetrassvet.ru. Итоговую стоимость врач называет после осмотра; актуальность уточняйте у администратора. <a href="{r}price/">Весь прайс →</a></p></section>'''
    tocs = ''
    if len(toc) > 2:
        tocs = '<nav class="toc" aria-label="Содержание страницы"><b>На странице</b>' + ''.join(f'<a href="#{slugify(t)}">{re.sub("<[^>]+>", "", t)}</a>' for t in toc) + ('<a href="#prices">Цены</a>' if gids else '') + '</nav>'
    rel = ''.join(f'<a href="{r}{x}/">{esc(NAME[x])}</a>' for x in p['related'])
    aside = f'''<aside class="aside">
 {tocs}
 <div class="aside-card"><b>Позвонить в клинику</b><p>Работаем круглосуточно, без выходных. Опишите ситуацию — администратор подскажет ближайшее время.</p>
 <a class="btn" href="{TEL}">{ICON["phone"]}<span>{PHONE}</span></a><a class="btn btn--ghost" href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}<span>Маршрут</span></a></div>
</aside>'''
    url = PROD + '/' + slug
    offers = [{'@type': 'Offer', 'name': n, 'price': int(re.sub(r'\D', '', pr)), 'priceCurrency': 'RUB'} for g in gids for n, pr in GROUPS[g][1] if pr and re.fullmatch(r'[\d ]+ ₽', pr)]
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld(slug),
          {'@type': 'MedicalWebPage', 'url': url, 'name': p['h1'], 'about': {'@id': CLINIC_ID}, 'inLanguage': 'ru-RU'}] +
          ([{'@type': 'Service', 'name': p['h1'], 'provider': {'@id': CLINIC_ID}, 'areaServed': {'@type': 'City', 'name': 'Жуковский'},
             'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': p['h1'], 'itemListElement': offers[:60]}}] if offers else [])}
    desc = re.sub('<[^>]+>', '', p['lead'])
    if len(desc) > 165: desc = desc[:160].rsplit(' ', 1)[0] + '…'
    s = head(p['seo'], desc, slug, ld) + '<body class="inner">\n' + header(slug)
    s += f'''<main id="main">
{page_hero(slug, esc(p['h1']), p['lead'], p.get('photo'), r)}
<div class="page" data-light><div class="wrap page__grid">
 <article class="prose">{render_blocks(p['body'], r)}{prices}
  <div class="related"><h2>Смотрите также</h2><div>{rel}<a href="{r}services/">Все услуги</a></div></div>
 </article>
 {aside}
</div></div>
{cta_band(r)}
</main>
'''
    s += footer(slug)
    write(f'{slug}/index.html', s)

# ------------------------------------------------------------------ услуги (хаб)
def build_services():
    slug = 'services'; r = '../'
    rows = ''
    for i, (s, t, d, items, ph) in enumerate(DIRECTIONS):
        li = ''.join(f'<li>{esc(x)}</li>' for x in items)
        rows += f'''<li class="dir" data-reveal><a class="dir__link" href="{r}{s}/">
 <span class="dir__n">{i+1:02d}</span><span class="dir__img">{pic(ph, r, sizes="(max-width:900px) 100vw, 30vw", alt="")}</span>
 <span class="dir__body"><span class="dir__t">{esc(t)}</span><span class="dir__d">{esc(d)}</span><ul>{li}</ul></span><span class="dir__go" aria-hidden="true">→</span></a></li>'''
    more = [('services/konsultaciya-veterinarnogo-vracha', 'Консультация ветеринарного врача'), ('services/vakcinaciya-zhivotnih', 'Вакцинация животных'),
            ('services/kastraciya', 'Кастрация животных'), ('services/kastraciya/sobaki', 'Кастрация собак'), ('services/stacionarnoe-lechenie-zhivotnih', 'Стационарное лечение'),
            ('grooming', 'Груминг'), ('preparation-for-analyzes', 'Подготовка к анализам'), ('preparation-for-ultrasound', 'Подготовка к УЗИ')]
    mh = ''.join(f'<a href="{r}{s}/">{esc(t)}</a>' for s, t in more)
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld_simple(slug, 'Услуги')]}
    s = head('Услуги ветеринарного центра в Жуковском — «ВетРассВет»', 'Терапия, хирургия, диагностика, анестезия, узкие специалисты, стационар, профилактика и кардиология. Круглосуточно, ул. Гудкова, 17А.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
<section class="ph"><div class="wrap ph__grid"><div class="ph__text"><nav class="crumbs" aria-label="Хлебные крошки"><a href="{r}">Главная</a> <span>/</span> <span aria-current="page">Услуги</span></nav>
<h1>Услуги</h1><p class="ph__lead">Здоровье ваших питомцев — наша забота. Восемь направлений помощи в одной клинике, круглосуточно.</p>
<div class="hero__actions"><a class="btn" href="{TEL}">{ICON["phone"]}<span>{PHONE}</span></a><a class="btn btn--ghost" href="{r}price/">{ICON["list"]}<span>Цены на услуги</span></a></div></div></div></section>
<section class="sec sec--tight" data-light><div class="wrap"><ul class="dirs">{rows}</ul>
<div class="more" data-reveal><h2>Ещё на сайте</h2><div class="chips">{mh}</div></div></div></section>
{cta_band(r)}
</main>
'''
    s += footer(slug); write('services/index.html', s)
def bc_ld_simple(slug, name):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Главная', 'item': PROD + '/'}, {'@type': 'ListItem', 'position': 2, 'name': name, 'item': PROD + '/' + slug}]}

def simple_hero(slug, h1, lead, r, extra=''):
    return f'''<section class="ph"><div class="wrap ph__grid"><div class="ph__text"><nav class="crumbs" aria-label="Хлебные крошки"><a href="{r}">Главная</a> <span>/</span> <span aria-current="page">{esc(NAME[slug])}</span></nav>
<h1>{h1}</h1><p class="ph__lead">{lead}</p>{extra}</div></div></section>'''

# ------------------------------------------------------------------ цены
def build_price():
    slug = 'price'; r = '../'
    chips = '<button class="chip" type="button" data-cat="all" aria-pressed="true">Все</button>' + ''.join(
        f'<button class="chip" type="button" data-cat="{c}" aria-pressed="false">{c}</button>' for c in PCATS)
    groups = ''.join(f'<section class="pgroup" data-cat="{CAT_OF[g]}" data-title="{esc(GROUPS[g][0])}" id="{g}"><h2>{esc(GROUPS[g][0])}</h2>{ptable(g, False)}</section>' for g in ORDERG)
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld_simple(slug, 'Цены')]}
    s = head('Цены ветеринарной клиники в Жуковском — прайс «ВетРассВет»', f'Прайс ветеринарного центра «ВетРассВет» в Жуковском: {TOTAL} позиций с поиском — приём, вакцинация, стерилизация, УЗИ, рентген, хирургия, стационар.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
{simple_hero(slug, 'Цены', f'{TOTAL} позиций прайса. Найдите услугу по названию или выберите раздел. Итоговую стоимость лечения врач называет после осмотра.', r, f'<div class="hero__actions"><a class="btn" href="{TEL}">{ICON["phone"]}<span>Уточнить у администратора</span></a></div>')}
<div class="wrap pl" data-pricelist data-light>
 <div class="pl__tools">
  <label class="pl__search">{ICON["search"]}<span class="sr-only">Поиск услуги</span><input id="q" type="search" placeholder="Например: УЗИ, кастрация кота, вакцинация" autocomplete="off"></label>
  <div class="pl__cats" role="group" aria-label="Разделы прайса">{chips}</div>
 </div>
 <p class="pl__count" aria-live="polite"></p>
 {groups}
 <p class="pl__empty" hidden>Ничего не нашлось. Позвоните — администратор подскажет: <a href="{TEL}">{PHONE}</a></p>
 <p class="prices__note">* Шкала ASA — оценка анестезиологического риска; класс определяет врач-анестезиолог после осмотра. Цены перенесены с vetrassvet.ru (обновление прайса — февраль 2026); там, где в исходном прайсе цена указана с ошибкой, стоит «Уточнить».</p>
</div>
</main>
'''
    s += footer(slug); write('price/index.html', s)

# ------------------------------------------------------------------ специалисты, отзывы, акции, контакты, политика
def team_cards(r, n=None):
    return ''.join(f'<figure class="tcard"><div class="tcard__img"><img src="{r}assets/img/team-{i}.webp" alt="{esc(nm)}" loading="lazy" width="700" height="900"></div><figcaption><b>{esc(nm)}</b>{esc(rl)}</figcaption></figure>' for i, (nm, rl) in enumerate(TEAM[:n] if n else TEAM))
def build_specialists():
    slug = 'specialists'; r = '../'
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld() | {'employee': [{'@type': 'Person', 'name': n, 'jobTitle': t} for n, t in TEAM]}, bc_ld_simple(slug, 'Специалисты')]}
    s = head('Ветеринарные врачи клиники «ВетРассВет» в Жуковском', 'Специалисты ветеринарного центра «ВетРассВет»: терапевты, хирурги, кардиолог, дерматолог, анестезиолог, специалист УЗИ.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
{simple_hero(slug, 'Специалисты', 'Наши врачи не только позаботятся о здоровье и хорошем самочувствии вашего питомца, но и с радостью ответят на все вопросы.', r)}
<section class="sec sec--tight" data-light><div class="wrap"><div class="team-grid">{team_cards(r)}</div>
<p class="team__note">Фотографии сотрудников — с сайта клиники.</p></div></section>
{cta_band(r)}
</main>
'''
    s += footer(slug); write('specialists/index.html', s)

def build_review():
    slug = 'review'; r = '../'
    q = ''.join(f'<figure class="quote" data-reveal><blockquote>{esc(t)}</blockquote><figcaption><b>{esc(a)}</b><span>{esc(d)}</span></figcaption></figure>' for a, d, t in REVIEWS)
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld_simple(slug, 'Отзывы')]}
    s = head('Отзывы о ветеринарной клинике «ВетРассВет» в Жуковском', 'Отзывы владельцев о ветеринарном центре «ВетРассВет» в Жуковском — с Яндекс Справочника.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
{simple_hero(slug, 'Отзывы', 'Оставьте отзыв о нас на Яндекс Картах — и получите скидку на следующий приём.', r, f'<div class="hero__actions"><a class="btn" href="{REVIEWS_URL}" target="_blank" rel="noopener"><span>Оставить отзыв</span></a><a class="btn btn--ghost" href="{REVIEWS_URL}" target="_blank" rel="noopener"><span>Все отзывы на Яндекс Картах ↗</span></a></div>')}
<section class="sec sec--tight" data-light><div class="wrap"><div class="quotes">{q}</div>
<p class="team__note">Отзывы опубликованы в Яндекс Справочнике; приведены с сайта клиники с сокращениями.</p></div></section>
</main>
'''
    s += footer(slug); write('review/index.html', s)

def build_promotions():
    slug = 'promotions'; r = '../'
    cards = [('Скидка за отзыв', 'Оставьте отзыв о нас на Яндекс Картах и получите скидку на следующий приём.', f'<a class="link-arrow" href="{REVIEWS_URL}" target="_blank" rel="noopener">Оставить отзыв <span>↗</span></a>'),
             ('Для собак-поводырей', 'Обслуживание бесплатно.', ''),
             ('Для ветеранов ВОВ и тружеников тыла', 'Обслуживание бесплатно.', '')]
    c = ''.join(f'<article class="promo" data-reveal><h2>{t}</h2><p>{d}</p>{l}</article>' for t, d, l in cards)
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld_simple(slug, 'Акции')]}
    s = head('Акции ветеринарной клиники «ВетРассВет» в Жуковском', 'Скидка за отзыв, бесплатное обслуживание собак-поводырей, ветеранов ВОВ и тружеников тыла.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
{simple_hero(slug, 'Акции', 'Постоянные предложения ветеринарного центра «ВетРассВет». Условия уточняйте у администратора.', r)}
<section class="sec sec--tight" data-light><div class="wrap"><div class="promos">{c}</div></div></section>
{cta_band(r)}
</main>
'''
    s += footer(slug); write('promotions/index.html', s)

def contact_block(r, h='h2'):
    return f'''<section class="sec contact" id="contacts">
 <img class="contact__bg" src="{r}assets/img/contact.webp" alt="" aria-hidden="true" loading="lazy">
 <div class="wrap contact__grid">
  <div data-reveal>
   <p class="eyebrow">Контакты</p>
   <{h} class="h2"><span class="reveal-line"><span>Мы рядом.</span></span><span class="reveal-line"><span><em>Даже ночью.</em></span></span></{h}>
   <dl class="fade">
    <dt>Адрес</dt><dd>Московская область, {ADDR}</dd>
    <dt>Телефон</dt><dd><a href="{TEL}">{PHONE}</a><br><a href="{TEL2}">{PHONE2}</a></dd>
    <dt>Режим</dt><dd>Круглосуточно, без выходных</dd>
   </dl>
   <div class="hero__actions fade">
    <a class="btn" href="{TEL}">{ICON["phone"]}<span>Позвонить сейчас</span></a>
    <a class="btn btn--ghost" href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}<span>Построить маршрут</span></a>
   </div>
  </div>
  <div class="map fade" data-reveal><button class="map__load" type="button" data-map="{MAP}"><b>Показать карту</b><span>Яндекс Карты · {ADDR}</span></button></div>
 </div>
</section>'''
def build_contacts():
    slug = 'contacts'; r = '../'
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld(), bc_ld_simple(slug, 'Контакты')]}
    s = head('Контакты ветеринарной клиники «ВетРассВет» — Жуковский, ул. Гудкова, 17А', f'Ветеринарный центр «ВетРассВет»: {ADDR}. Круглосуточно. Телефоны {PHONE}, {PHONE2}.', slug, ld)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
<section class="ph ph--slim"><div class="wrap"><nav class="crumbs" aria-label="Хлебные крошки"><a href="{r}">Главная</a> <span>/</span> <span aria-current="page">Контакты</span></nav></div></section>
{contact_block(r, 'h1')}
</main>
'''
    s += footer(slug); write('contacts/index.html', s)

def build_privacy():
    slug = 'privacy-police'; r = '../'
    src = open(os.path.join(R, 'raw/privacy-police.html'), encoding='utf-8').read()
    src = re.sub(r'<(script|style)\b.*?</\1>', '', src, flags=re.S)
    body = ''
    for m in re.finditer(r'<(h[123]) class="t017__title[^>]*>(.*?)</\1>|<div field="text" class="t-text[^"]*">(.*?)</div>', src, re.S):
        if m[1]:
            t = ' '.join(html.unescape(re.sub('<[^>]+>', ' ', m[2])).split())
            if m[1] == 'h1': continue
            body += f'<{m[1]}>{esc(t)}</{m[1]}>'
        else:
            t = re.sub(r'<br\s*/?>', '\n', m[3]); t = html.unescape(re.sub('<[^>]+>', '', t)).strip()
            for para in [x.strip() for x in t.split('\n') if x.strip()]: body += f'<p>{esc(para)}</p>'
    s = head('Политика конфиденциальности — «ВетРассВет»', 'Политика конфиденциальности сайта ветеринарного центра «ВетРассВет».', slug)
    s += '<body class="inner">\n' + header(slug) + f'''<main id="main">
{simple_hero(slug, 'Политика конфиденциальности', 'Какие данные может получать администрация сайта vetrassvet.ru и как они используются.', r)}
<div class="page" data-light><div class="wrap"><article class="prose prose--narrow">{body}</article></div></div>
</main>
'''
    s += footer(slug); write('privacy-police/index.html', s)

# ------------------------------------------------------------------ главная
def build_home():
    r = ''
    items = ''; stage = ''
    for i, (s_, t, d, its, ph) in enumerate(DIRECTIONS):
        li = ' · '.join(its)
        items += f'''<li class="svc__item"><button class="svc__btn" type="button" aria-expanded="false" aria-controls="svc-{i}"><span class="n">{i+1:02d}</span><span class="t">{esc(t)}</span></button>
<div class="svc__more" id="svc-{i}"><div>{pic(ph, r, sizes="100vw", alt="")}<p>{esc(d)}</p><p class="svc__tags">{esc(li)}</p><a class="link-arrow" href="{s_}/">Подробнее <span>→</span></a></div></div></li>'''
        stage += pic(ph, r, sizes='45vw')
    exams = ''.join(f'<li class="exam" data-reveal><a href="{u}/"><span class="exam__img">{pic(k, r, sizes="(max-width:900px) 50vw, 30vw", alt="")}</span><b>{t}</b><span>{esc(d)}</span></a></li>' for t, d, k, u in EXAMS)
    prin = ''.join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in PRINCIPLES)
    rev = ''.join(f'<figure class="quote fade"><blockquote>«{esc(t if len(t) < 260 else t[:250].rsplit(" ", 1)[0] + "…")}»</blockquote><figcaption><b>{esc(a)}</b><span>{esc(d)}</span></figcaption></figure>' for a, d, t in REVIEWS[:4])
    keyrows = ptable('priem', False)
    ld = {'@context': 'https://schema.org', '@graph': [clinic_ld() | {'employee': [{'@type': 'Person', 'name': n, 'jobTitle': t} for n, t in TEAM]},
          {'@type': 'WebSite', '@id': PROD + '/#website', 'url': PROD + '/', 'name': 'ВетРассВет', 'inLanguage': 'ru-RU', 'publisher': {'@id': CLINIC_ID}}]}
    title = 'Ветеринарная клиника в Жуковском круглосуточно — «ВетРассВет»'
    desc = f'Ветеринарный центр «ВетРассВет»: {ADDR}. Круглосуточно: терапия, хирургия, УЗИ, рентген, лаборатория, стационар, узкие специалисты. ☎ {PHONE}'
    s = head(title, desc, '', ld) + '<body class="home">\n' + header('')
    s += f'''<main id="main">
<section class="hero" aria-label="ВетРассВет — круглосуточная ветеринарная клиника">
 <div class="hero__pin">
  <canvas class="hero__sky" data-frames="assets/img/hero-1.webp assets/img/hero-2.webp assets/img/hero-3.webp" data-frames-m="assets/img/hero-m-1.webp assets/img/hero-m-2.webp assets/img/hero-m-3.webp" data-sun="0.401 0.579" data-sun-m="0.248 0.589" data-focus-m="0.6" aria-hidden="true"></canvas>
  <img class="hero__poster" src="assets/img/hero-1.webp" alt="" aria-hidden="true" fetchpriority="high">
  <div class="hero__vignette"></div>
  <div class="hero__grain"></div>
  <div class="hero__copy">
   <p class="hero__status"><i></i>Ветеринарный центр · Жуковский · круглосуточно</p>
   <h1>Чтобы у&nbsp;них <em>было завтра.</em></h1>
   <p class="hero__sub">Терапия, диагностика, хирургия и&nbsp;стационар — днём и&nbsp;ночью для тех, кто не&nbsp;может рассказать, где болит.</p>
   <div class="hero__actions">
    <a class="btn" href="{TEL}">{ICON["phone"]}<span>Позвонить {PHONE}</span></a>
    <a class="btn btn--ghost" href="{ROUTE}" target="_blank" rel="noopener">{ICON["route"]}<span>Как добраться</span></a>
   </div>
   <p class="hero__addr"><b>{ADDR}</b><br>Работаем 24 часа, без выходных.</p>
  </div>
  <p class="hero__phrase" aria-hidden="true">Мы рядом. Даже ночью.</p>
  <div class="hero__bottom"><span class="hero__hint"><span></span>Прокрутите навстречу рассвету</span><a class="hero__skip" href="#about">Пропустить</a></div>
  <p class="hero__credit">Сцена — компьютерная визуализация</p>
  <div class="hero__progress"></div>
  <div class="hero__wash"></div>
  <div class="hero__flash" aria-hidden="true"></div>
  <div class="hero__brand" aria-hidden="true">
   <span class="hero__mark">{MARK}</span>
   <p class="hero__name wm"><span>Вет</span><span class="wm__o">Расс</span><span>Вет</span></p>
   <span class="hero__line"></span>
   <p class="hero__tag">Ветеринарный центр · Жуковский · 24/7</p>
  </div>
 </div>
</section>

<section class="sec about" id="about" data-light>
 <div class="wrap about__grid">
  <div class="about__text" data-reveal>
   <p class="eyebrow">О клинике</p>
   <h2 class="h2"><span class="reveal-line"><span>Точный диагноз —</span></span><span class="reveal-line"><span><em>в&nbsp;любое время.</em></span></span></h2>
   <div class="fade about__p">
    <p>Ветеринарный центр «ВетРассВет» оснащён высококлассным оборудованием последнего поколения. Мы проводим широкий спектр врачебных манипуляций, в том числе хирургические вмешательства различной степени сложности и реабилитацию пациентов.</p>
    <p>Это многопрофильный центр, где работают опытные врачи узких специальностей с широкими возможностями диагностики и лечения.</p>
   </div>
   <ul class="facts fade">
    <li><b>24/7</b>приём и стационар без выходных</li>
    <li><b>8</b>направлений помощи</li>
    <li><b>15 минут</b>результат анализа крови в собственной лаборатории</li>
    <li><b>{TOTAL}</b>позиций в открытом прайсе</li>
   </ul>
  </div>
  <figure class="about__media" data-reveal>{pic('or-doc', r, sizes='(max-width:900px) 100vw, 45vw')}<figcaption>Операционная «ВетРассВет»</figcaption></figure>
 </div>
</section>

<section class="sec svc" id="services">
 <div class="wrap">
  <div class="svc__head" data-reveal>
   <div><p class="eyebrow">Услуги</p><h2 class="h2"><span class="reveal-line"><span>Здоровье питомцев —</span></span><span class="reveal-line"><span><em>наша забота.</em></span></span></h2></div>
   <p class="fade">Восемь направлений в одной клинике. Выберите нужное — расскажем подробнее и покажем цены.</p>
  </div>
  <div class="svc__grid">
   <ul class="svc__list">{items}</ul>
   <div class="svc__stage" aria-hidden="true">{stage}</div>
  </div>
  <p class="svc__all-l"><a class="btn btn--ghost" href="services/">Все услуги</a><a class="btn btn--ghost" href="price/">{ICON["list"]}<span>Цены</span></a></p>
 </div>
</section>

<section class="sec exams" id="diagnostics" data-light>
 <div class="wrap">
  <div class="sec__head" data-reveal><div><p class="eyebrow">Обследование</p><h2 class="h2"><span class="reveal-line"><span>Чтобы лечить,</span></span><span class="reveal-line"><span><em>нужно понимать.</em></span></span></h2></div>
  <p class="lead fade">Собственная лаборатория, УЗИ, ЭХОКГ, цифровой рентген и эндоскопия — на фото настоящее оборудование клиники.</p></div>
  <ul class="exams__grid">{exams}</ul>
 </div>
</section>

<section class="sec team" id="team" data-light>
 <div class="wrap team__head" data-reveal>
  <div><p class="eyebrow">Специалисты</p><h2 class="h2"><span class="reveal-line"><span>За каждым решением —</span></span><span class="reveal-line"><span><em>человек.</em></span></span></h2></div>
  <div class="team__ctrl"><button type="button" data-team="prev" aria-label="Назад">←</button><button type="button" data-team="next" aria-label="Вперёд">→</button></div>
 </div>
 <div class="team__track" tabindex="0" aria-label="Специалисты клиники">{team_cards(r)}</div>
 <div class="wrap"><p class="team__more"><a class="link-arrow" href="specialists/">Все специалисты <span>→</span></a></p></div>
</section>

<section class="sec principles" id="principles">
 <div class="wrap principles__grid">
  <div data-reveal><p class="eyebrow">Принципы</p><h2 class="h2"><span class="reveal-line"><span>С первого дня</span></span><span class="reveal-line"><span><em>мы держимся</em></span></span><span class="reveal-line"><span><em>четырёх правил.</em></span></span></h2>
   <ol class="principles__list fade">{prin}</ol></div>
  <figure class="principles__media" data-reveal>{pic('cages', r, sizes='(max-width:900px) 100vw, 40vw')}<figcaption>Стационар клиники</figcaption></figure>
 </div>
</section>

<section class="sec prices" id="prices" data-light>
 <div class="wrap prices__grid">
  <div data-reveal>
   <p class="eyebrow">Цены</p>
   <h2 class="h2"><span class="reveal-line"><span>Стоимость</span></span><span class="reveal-line"><span>без лишних</span></span><span class="reveal-line"><span><em>вопросов.</em></span></span></h2>
   <p class="lead fade">В открытом прайсе {TOTAL} позиций. Есть поиск по названию услуги.</p>
   <p class="fade"><a class="btn btn--dark" href="price/">Открыть весь прайс</a></p>
  </div>
  <div class="fade" data-reveal>
   <p class="ptable__cap">Приём в клинике</p>{keyrows}
   <p class="prices__note">Итоговую стоимость лечения врач называет после осмотра.</p>
  </div>
 </div>
</section>

<section class="eye" aria-label="Для вас они — часть жизни. Для них вы — весь мир.">
 <div class="eye__pin">
  <img class="eye__img" src="assets/img/eye.webp" alt="" aria-hidden="true" loading="lazy">
  <p class="eye__q"><span>Для вас они — часть жизни.</span><span>Для них вы — <em>весь мир.</em></span></p>
  <p class="eye__credit">Компьютерная визуализация</p>
 </div>
</section>

<section class="sec rev" id="reviews" data-light>
 <div class="wrap" data-reveal>
  <p class="eyebrow">Отзывы</p>
  <h2 class="h2"><span class="reveal-line"><span>Истории, которые</span></span><span class="reveal-line"><span><em>закончились хорошо.</em></span></span></h2>
  <div class="rev__track">{rev}</div>
  <div class="rev__src fade"><a class="btn btn--dark" href="review/">Все отзывы</a><span>Оставьте отзыв на Яндекс Картах — получите скидку на следующий приём. <a href="promotions/">Акции →</a></span></div>
 </div>
</section>

{contact_block(r)}
</main>
'''
    s += footer(''); write('index.html', s)

def build_misc():
    s = head('Страница не найдена — ВетРассВет', 'Страница не найдена.', '404')
    s += '<body class="inner">\n' + header('') + f'''<main id="main"><section class="ph" style="min-height:80svh"><div class="wrap">
<p class="crumbs">Ошибка 404</p><h1>Такой страницы <em>нет.</em></h1>
<p class="ph__lead">Возможно, адрес изменился. Если питомцу нужна помощь — звоните, мы на связи круглосуточно.</p>
<div class="hero__actions"><a class="btn" href="{TEL}">{ICON["phone"]}<span>{PHONE}</span></a><a class="btn btn--ghost" href="./">На главную</a></div>
</div></section></main>''' + footer('')
    s = s.replace('<head>', f'<head>\n<base href="{BASE}">', 1)
    write('404.html', s)
    write('robots.txt', '# Превью редизайна. На боевом домене заменить на Allow и указать Sitemap.\nUser-agent: *\nDisallow: /\n')
    urls = [''] + ['services', 'price', 'specialists', 'review', 'promotions', 'contacts', 'privacy-police'] + list(PAGES)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f' <url><loc>{PROD}/{u}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    write('site.webmanifest', json.dumps({'name': 'ВетРассВет', 'short_name': 'ВетРассВет', 'start_url': './', 'display': 'standalone',
        'background_color': '#082418', 'theme_color': '#082418', 'icons': [{'src': 'assets/icon.svg', 'sizes': 'any', 'type': 'image/svg+xml'},
        {'src': 'assets/img/apple-touch-icon.png', 'sizes': '180x180', 'type': 'image/png'}]}, ensure_ascii=False, indent=1))
    write('assets/icon.svg', MARK.replace(' aria-hidden="true" focusable="false"', ''))
    write('.nojekyll', '')

build_home(); build_services(); build_price(); build_specialists(); build_review(); build_promotions(); build_contacts(); build_privacy()
for sl in PAGES: build_service(sl)
build_misc()
print('ok pages', 2 + 6 + len(PAGES), 'prices', TOTAL)
bad = [(g, n) for g in ORDERG for n, p in GROUPS[g][1] if not p]
print('уточнить:', len(bad), bad[:12])
