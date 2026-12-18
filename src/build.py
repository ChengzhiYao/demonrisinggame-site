#!/usr/bin/env python3
"""Builds the static site: / (English), /zh/ (Chinese), /blog/ from posts/*.md, sitemap.xml.
Run from the repo root:  python3 src/build.py
Posts: posts/<slug>.md with a header block:
---
title: ...
description: ...
date: 2026-12-18
lang: en            (en or zh)
image: /img/contract_en.webp   (optional)
---
"""
import html, json, os, re, shutil, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src'); OUT = os.path.join(ROOT, 'public')
SITE = 'https://demonrisinggame.com'
DEMO = 'https://store.steampowered.com/app/4773470/'
FULL = 'https://store.steampowered.com/app/4753210/'

T = {
 'en': dict(
  lang='en', path='/', home='/', brand='DEMON RISING', other_href='/zh/', other_lang='中文',
  title='Demon Rising — a roguelite where your demons talk back (offline AI)',
  desc='Rule as the Demon Lord. Hire demons who negotiate, lie and sign blood contracts, powered by AI that runs offline on your PC. Voxel auto-battles, fusion, awakening and a hero who remembers every run. Free demo on Steam.',
  nav_features='Features', nav_blog='Devlog', wishlist='Wishlist',
  logo_html='DEMON<br>RISING', tagline='You are the Demon Lord. Your demons talk back.',
  play_demo='Play the free demo', wishlist_long='Wishlist on Steam',
  hero_hint='Offline AI · no internet, no subscription · Windows',
  pitch='Build an army of demons, conquer a voxel world one road at a time, and watch the fights explode on screen. But first you have to hire them, and every demon has a mind of its own: they haggle over pay, hide their past, take offense, and remember how you treated them. All of it runs on a small AI model inside the game, right on your PC.',
  gallery_title='Screenshots', faq_title='Questions', final_title='Rise. The demo is free.',
  footer='Demon Rising · made by one designer, Jestaz Yao · © 2026',
 ),
 'zh': dict(
  lang='zh', path='/zh/', home='/zh/', brand='魔王崛起', other_href='/', other_lang='English',
  title='魔王崛起 Demon Rising — 魔将会顶嘴的 Roguelite（离线本地 AI）',
  desc='扮演魔王，招募会讨价还价、会撒谎、会签血契的魔将。对话由在你电脑上离线运行的 AI 驱动。方块风格自动战斗、融合、觉醒，还有一个记得你每一局的勇者。Steam 免费试玩。',
  nav_features='特色', nav_blog='开发日志', wishlist='加入愿望单',
  logo_html='魔王崛起<small>DEMON RISING</small>', tagline='你是魔王。你的魔将，会顶嘴。',
  play_demo='免费试玩', wishlist_long='在 Steam 加入愿望单',
  hero_hint='离线 AI · 不用联网、不用订阅 · Windows',
  pitch='招兵买马，一条路一条路地征服这个方块世界，看战斗在屏幕上炸开。不过先得把人招进来：每个魔将都有自己的心思，会跟你讨价还价、藏着自己的过去、会记仇，也记得你怎么待过他。这一切都由游戏里一个小小的 AI 模型驱动，就在你自己的电脑上跑。',
  gallery_title='游戏截图', faq_title='常见问题', final_title='崛起吧。试玩免费。',
  footer='魔王崛起 · 独立设计师 Jestaz Yao 制作 · © 2026',
 ),
}

FEATURES = {
 'en': [
  ('contract', 'Local AI dialogue', 'Haggle. Then sign in blood.', 'Interview recruits by just typing. They open high and hide their price. Offer "40 souls in two days" and they will take it, push back or ask for collateral. Then you sign the contract with your own mouse, and break it at your peril.'),
  ('haggle', 'Demons with minds of their own', 'Every demon remembers.', 'Applicants lie about their level and their past. Catch them out or pay for it after the first battle. Underpay your army and they grumble, steal, or walk.'),
  ('kill', 'Auto-battles that hit hard', 'Watch it explode.', 'Set your formation and let them fight. Close-ups, slow motion, screen-shattering finishers and TRIPLE KILLs, across a different battlefield for every chapter and boss.'),
  ('boss', 'Bosses with a grudge', 'Heroes come for you.', 'The holy city sends its champions, and holy choirs mean danger. Every boss has phases, and the higher you climb the difficulty ladder, the more of them you will see.'),
  ('map', 'A world to conquer', 'One road at a time.', 'March your army across a voxel map. Take a place and every other road on that tier is gone for good. What you conquer turns to your land.'),
  ('rank', 'Fuse. Awaken. Rise.', 'Three become one.', 'Fuse three demons into a stronger one, awaken hidden classes, and gear them up. The armor actually shows on their blocky bodies.'),
 ],
 'zh': [
  ('contract', '本地 AI 对话', '先讨价还价，再签血契。', '直接打字面试求职者。他们先开高价，底价藏着不说。你说「两天后给你 40 灵魂」，他们会答应、加码，或者要你押点东西。谈妥了用鼠标亲笔签下契约，违约后果自负。'),
  ('haggle', '有自己心思的魔将', '每个魔将都记仇。', '求职者会在等级和过去上撒谎，当场戳穿，或者等第一仗打完再付出代价。工资给少了，他们会抱怨、偷东西，甚至走人。'),
  ('kill', '有冲击力的自动战斗', '看它炸开。', '排好阵型让他们去打。特写、慢动作、屏幕碎裂的最后一击、三杀大字，每一章、每个首领都有自己的战场。'),
  ('boss', '记仇的首领', '勇者找上门来了。', '圣城派来了英雄，神圣的合唱响起，意味着危险。每个首领都有阶段变化，难度越往上，你见到的越多。'),
  ('map', '一个等你征服的世界', '一条路一条路地打。', '带着大军在方块地图上行军。占下一个地方，同一层的其他路就永远断了。打下来的地方，都会变成你的领地。'),
  ('rank', '融合，觉醒，崛起。', '三合一。', '把三个魔将融合成更强的一个，觉醒隐藏职业，给他们穿上装备，盔甲会真的穿在方块身上。'),
 ],
}
GALLERY = {'en': ['battle', 'hall_en', 'worldmap_en', 'contract_en', 'kill_en', 'rank_en'],
           'zh': ['battle', 'firsthero_zh', 'map_zh', 'contract_zh', 'kill_zh', 'rank_zh']}
FAQ = {
 'en': [
  ('Does the AI need internet or an account?', 'No. The AI model ships with the game and runs offline on your PC. No servers, no subscription, nothing you type leaves your computer.'),
  ('What does the AI actually do?', 'It voices your demons and the heroes you meet: interviews, haggling, council arguments and private talks. The Steam store page lists exactly where AI was used in making the game.'),
  ('What are the system requirements?', 'Windows 10/11 64-bit. The AI model needs a few GB of disk space and runs best with a dedicated GPU. Full requirements are on the Steam page.'),
  ('Is there a demo?', 'Yes. The free demo is the whole first chapter.'),
 ],
 'zh': [
  ('AI 要联网或者登录账号吗？', '不用。AI 模型跟游戏一起安装，在你的电脑上离线运行。没有服务器、不用订阅，你打的字不会离开你的电脑。'),
  ('AI 具体负责什么？', '负责魔将和勇者说话：面试、讨价还价、魔将会议上的争吵、私下聊天。游戏制作中哪些地方用到了 AI，Steam 商店页写得清清楚楚。'),
  ('电脑配置要求？', 'Windows 10/11 64 位。AI 模型要占几 GB 硬盘，有独立显卡跑得更顺。完整配置见 Steam 页面。'),
  ('有试玩版吗？', '有。免费试玩版就是完整的第一章。'),
 ],
}

def shot(name, alt):
    return f'<div class="shot"><img src="/img/{name}.webp" alt="{html.escape(alt)}" loading="lazy" width="1280" height="720"></div>'

def render(lang):
    t = dict(T[lang])
    suf = '_en' if lang == 'en' else '_zh'
    feats = []
    for key, kicker, h3, p in FEATURES[lang]:
        img = key + suf
        feats.append(f'<article class="feature">{shot(img, h3)}<div><div class="kicker">{kicker}</div><h3>{h3}</h3><p>{p}</p></div></article>')
    t['features'] = '\n'.join(feats)
    t['gallery'] = ''.join(shot(g, 'Demon Rising screenshot') for g in GALLERY[lang])
    t['faq'] = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ[lang])
    page = open(os.path.join(SRC, 'page.html'), encoding='utf-8').read()
    return re.sub(r'\{\{(\w+)\}\}', lambda m: t[m.group(1)], page)

# ---------- tiny markdown ----------
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1" loading="lazy">', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    return s

def md(text):
    out, para, lst = [], [], []
    def flush():
        if para: out.append('<p>' + inline(' '.join(para)) + '</p>'); para.clear()
        if lst: out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in lst) + '</ul>'); lst.clear()
    for line in text.splitlines():
        s = line.strip()
        if not s: flush(); continue
        if s.startswith('## '): flush(); out.append(f'<h2>{inline(s[3:])}</h2>'); continue
        if s.startswith('### '): flush(); out.append(f'<h3>{inline(s[4:])}</h3>'); continue
        if s.startswith('- '): para and flush(); lst.append(s[2:]); continue
        if s.startswith('!['): flush(); out.append(inline(s)); continue
        lst and flush(); para.append(s)
    flush()
    return '\n'.join(out)

def parse_post(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S)
    meta = dict(l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    meta['slug'] = os.path.splitext(os.path.basename(path))[0]
    meta['body'] = m.group(2)
    return meta

def shell(lang, title, desc, path, inner, image='/img/og.jpg', ld=''):
    t = T[lang]
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/img/icon.png"><meta property="og:type" content="article"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{SITE}{image}"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jersey+10&family=ZCOOL+QingKe+HuangYou&family=Noto+Sans+SC:wght@400;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">{ld}</head><body class="lang-{lang}">
<header class="topbar"><a class="brand" href="{t['home']}">{t['brand']}</a><nav><a href="/blog/">{t['nav_blog']}</a>
<a class="btn btn-small" href="{FULL}?utm_source=blog&utm_medium=nav" rel="noopener">{t['wishlist']}</a></nav></header>
{inner}
<footer class="foot"><p>{t['footer']}</p></footer></body></html>'''

def cta(lang):
    t = T[lang]
    return (f'<div class="cta-box"><div class="ctas" style="justify-content:center">'
            f'<a class="btn btn-blood" href="{DEMO}?utm_source=blog&utm_medium=post" rel="noopener">{t["play_demo"]}</a>'
            f'<a class="btn btn-gold" href="{FULL}?utm_source=blog&utm_medium=post" rel="noopener">{t["wishlist_long"]}</a></div></div>')

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'zh'))
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
    for f in ('site.css', 'hero.js'): shutil.copy(os.path.join(SRC, f), OUT)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(render('en'))
    open(os.path.join(OUT, 'zh', 'index.html'), 'w', encoding='utf-8').write(render('zh'))
    posts = []
    pdir = os.path.join(ROOT, 'posts')
    for f in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
        if f.endswith('.md'): posts.append(parse_post(os.path.join(pdir, f)))
    posts.sort(key=lambda p: p.get('date', ''), reverse=True)
    os.makedirs(os.path.join(OUT, 'blog'))
    for p in posts:
        lang = p.get('lang', 'en')
        path = f'/blog/{p["slug"]}/'
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p.get('description', ''), "datePublished": p.get('date', ''), "author": {"@type": "Person", "name": "Jestaz Yao"}, "image": SITE + p.get('image', '/img/og.jpg'), "mainEntityOfPage": SITE + path}, ensure_ascii=False) + '</script>'
        inner = (f'<article class="post"><h1>{html.escape(p["title"])}</h1><div class="meta">{p.get("date","")} · Jestaz Yao</div>'
                 f'{md(p["body"])}{cta(lang)}<p><a href="/blog/">← {T[lang]["nav_blog"]}</a></p></article>')
        d = os.path.join(OUT, 'blog', p['slug']); os.makedirs(d)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(shell(lang, p['title'] + ' — Demon Rising', p.get('description', ''), path, inner, p.get('image', '/img/og.jpg'), ld))
    items = ''.join(f'<a class="item" href="/blog/{p["slug"]}/"><strong>{html.escape(p["title"])}</strong><span>{p.get("date","")} · {html.escape(p.get("description",""))}</span></a>' for p in posts)
    inner = f'<section class="blog-list"><h1>Devlog</h1><p style="color:var(--muted)">Notes from building Demon Rising, a roguelite with offline AI characters. 开发日志。</p>{items}</section>'
    open(os.path.join(OUT, 'blog', 'index.html'), 'w', encoding='utf-8').write(shell('en', 'Devlog — Demon Rising', 'Development notes on Demon Rising: local offline AI NPCs, voxel auto-battles and roguelite design.', '/blog/', inner))
    today = datetime.date.today().isoformat()
    urls = [('/', today), ('/zh/', today), ('/blog/', today)] + [(f'/blog/{p["slug"]}/', p.get('date', today)) for p in posts]
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>' for u, d in urls) + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('built', len(posts), 'posts')

if __name__ == '__main__':
    main()
