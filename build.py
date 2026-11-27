"""Generate the public site from the same JSON files edited by Pages CMS."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import json, os, re, shutil

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ROOT / 'public', OUT)
def read(path):
    return json.loads(path.read_text())
site = read(ROOT / 'content/settings.json')
def e(value):
    return escape(str(value or ''), quote=True)
def web(value):
    try:
        return bool(urlsplit(value).hostname and urlsplit(value).scheme in ('http', 'https'))
    except ValueError:
        return False
origin = (site.get('domain') or os.getenv('URL') or os.getenv('SITE_URL') or ('https://' + os.environ['VERCEL_PROJECT_PRODUCTION_URL'] if os.getenv('VERCEL_PROJECT_PRODUCTION_URL') else 'http://localhost:8000')).rstrip('/')
if not web(origin):
    raise ValueError('Enter a full website address in the Domain field.')
def asset(value):
    return e(value) if value and value.startswith('/media/') else ''
items = []
routes = set()
for group in ('pages','services','posts'):
    for path in sorted((ROOT/'content'/group).glob('*.json')):
        p = read(path)
        if not p.get('published'):
            continue
        slug = p['slug']
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug):
            raise ValueError(f'Invalid URL slug in {path.name}')
        route = {'pages':'/', 'posts':'/blog/', 'services':'/services/'}[group] + slug + '/'
        if group=='pages' and slug=='home':
            route='/'
        if route in routes or route in ('/admin/','/media/'):
            raise ValueError(f'Duplicate or reserved URL: {route}')
        routes.add(route)
        items.append(dict(p,group=group,route=route))
items.sort(key=lambda p:(float(p.get('order') or 0),p['title']))
def link(path,label,css=''):
    if path not in routes and not web(path or ''):
        return ''
    return f'<a class="{css}" href="{e(path)}">{e(label)}</a>' if label else ''
def photo(p,css):
    src=asset(p.get('image'))
    return f'<img class="{css}" src="{src}" alt="{e(p.get("alt"))}">' if src else ''
brand=e(site['brand'])
mark=asset(site.get('logo')) or '/media/mark.svg'
brandlink=f'<a class="brand" href="/"><img src="{mark}" alt=""><span>{brand}<small>{e(site.get("tagline"))}</small></span></a>'
nav=''.join(link(p['route'],p['title']) for p in items if p.get('menu'))
cta=link(site.get('cta_path'),site.get('cta_label'),'button')
social=''
for channel in site.get('social') or []:
    if web(channel.get('url','')):
        icon=asset(channel.get('icon'))
        img=f'<img width="20" height="20" src="{icon}" alt=""> ' if icon else ''
        social+=f'<a href="{e(channel["url"])}">{img}{e(channel.get("label"))}</a> '
def directory(group,limit=None):
    entries=[p for p in items if p['group']==group]
    if limit: entries=entries[:limit]
    categories=list(dict.fromkeys(p.get('category') or '' for p in entries))
    result=''
    for cat in categories:
        if cat:result+='<h3>'+e(cat)+'</h3>'
        result+='<div class="cards">'
        for p in entries:
            if (p.get('category') or '')!=cat:continue
            result+=f'<a class="card" href="{p["route"]}">{photo(p,"thumb")}<div><h3>{e(p["title"])} <span aria-hidden="true">↗</span></h3><p>{e(p.get("summary"))}</p></div></a>'
        result+='</div>'
    return result
def write(route,html):
    dest=OUT/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(html)
for p in items:
    layout=p.get('layout','article')
    heading=f'<div class="intro"><div class="eyebrow">{e(p.get("eyebrow") or p.get("category"))}</div><h1>{e(p["title"])}</h1><p>{e(p.get("summary"))}</p>'
    if layout=='home':heading+=link(site.get('hero_path'),site.get('hero_label'),'button')
    content=f'<section class="hero {("split" if p.get("image") else "")}">{heading}</div>{photo(p,"cover")}</section>'
    for paragraph in (p.get('body') or '').split('\n\n'):
        if paragraph.strip():content+='<p class="body">'+e(paragraph).replace('\n','<br>')+'</p>'
    for section in p.get('sections') or []:
        content+='<section class="extra">'
        if section.get('heading'):content+='<h2>'+e(section['heading'])+'</h2>'
        content+=photo(section,'section-image')
        for paragraph in (section.get('text') or '').split('\n\n'):
            if paragraph.strip():content+='<p class="body">'+e(paragraph)+'</p>'
        content+=link(section.get('link_url'),section.get('link_label'),'button')+'</section>'
    if layout in ('blog','services'):
        content+=directory('posts' if layout=='blog' else 'services')
    if layout=='home':
        for group,key,listing in [('services','services_heading','services'),('posts','blog_heading','blog')]:
            if not p.get('show_services' if group=='services' else 'show_journal',True):continue
            if not any(x['group']==group for x in items):continue
            target=next((x['route'] for x in items if x.get('layout')==listing),'')
            content+=f'<section><div class="sectionhead"><h2>{e(site.get(key))}</h2>{link(target,site.get("all_label"))}</div>{directory(group,3)}</section>'
    if layout=='contact':
        for key,prefix in [('email','mailto:'),('phone','tel:')]:
            if site.get(key):content+=f'<a class="button" href="{prefix}{e(site[key])}">{e(site[key])}</a> '
    elif p['group']=='services':content+=cta
    canonical=p.get('canonical') if web(p.get('canonical','')) else origin+p['route']
    title=e(p.get('meta_title') or p['title'])
    desc=e(p.get('meta_description') or p.get('summary'))
    cover=asset(p.get('image'))
    ogimg=f'<meta property="og:image" content="{e(origin)}{cover}">' if cover else ''
    write(p['route'],f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{e(canonical)}"><meta name="robots" content="{'noindex,follow' if p.get('noindex') else 'index,follow'}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{e(canonical)}">{ogimg}<link rel="icon" href="{asset(site.get('favicon')) or '/media/mark.svg'}"><link rel="stylesheet" href="/style.css"></head><body><a class="skip" href="#main">Skip to content</a><header>{brandlink}<nav aria-label="Main">{nav}</nav>{cta}</header><main id="main">{content}</main><footer>{brandlink}<p>{e(site.get('footer'))}</p><div>{social}</div></footer></body></html>''')
write('/admin/','<!doctype html><html lang="en"><meta charset="utf-8"><title>Content dashboard</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=https://app.pagescms.org/"><a href="https://app.pagescms.org/">Open the content dashboard</a></html>')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+e(origin+p['route'])+'</loc></url>' for p in items if not p.get('noindex') and (not p.get('canonical') or p['canonical']==origin+p['route']))+'</urlset>')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: '+origin+'/sitemap.xml\n')
(OUT/'404.html').write_text('<!doctype html><html lang="en"><meta name="viewport" content="width=device-width"><title>Page unavailable</title><link rel="stylesheet" href="/style.css"><main><h1>Page unavailable</h1><a href="/">Return home</a></main></html>')
print(f'Built {len(items)} published pages.')
