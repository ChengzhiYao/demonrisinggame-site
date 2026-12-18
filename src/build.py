#!/usr/bin/env python3
"""Builds the static site into public/:
  /       English castle walk-through (8 chambers, click to go deeper)
  /zh/    Chinese version
  /blog/  devlog built from posts/*.md  (header: title, description, date, lang, image)
Run from the repo root:  python3 src/build.py
Needs: fonttools + brotli (pip install fonttools brotli) only when the Chinese fonts must be rebuilt;
the Chinese font files in fonts/ are reused if the text didn't change.
"""
import html, json, os, re, shutil, datetime, hashlib, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src'); OUT = os.path.join(ROOT, 'public')
SITE = 'https://demonrisinggame.com'
DEMO = 'https://store.steampowered.com/app/4773470/?utm_source=site'
FULL = 'https://store.steampowered.com/app/4753210/?utm_source=site'
ZH_FONT_SRC = os.environ.get('DR_FONT_DIR', os.path.join(ROOT, 'fonts', 'src'))  # full source fonts (OFL), used to cut the Chinese subsets; never deployed

ROOMS = ['gate', 'prologue', 'recruit', 'spire', 'lookout', 'battle', 'hero', 'throne']
EMBLEM = {'gate': 'castle_core', 'prologue': 'dungeon', 'recruit': 'recruit_office', 'spire': 'armory', 'lookout': 'war_room', 'battle': 'battle', 'hero': 'council', 'throne': 'castle_core'}

T = {
 'en': dict(
  lang='en', path='/', other_href='/zh/', other_lang='中文', other_code='zh', brand='Demon Castle',
  title='Demon Rising — the roguelite where your demons talk back (offline AI)',
  desc='Rule as the Demon Lord. Hire demons who haggle, lie and sign blood contracts, voiced by an AI that runs offline on your PC. Voxel auto-battles, fusion, bosses. Free demo on Steam.',
  tagline='Your castle lies in ruin. Your demons talk back.',
  enter='Enter the castle', demo_short='Free demo on Steam', codex='Codex', devlog='Devlog',
  hint='▸ 7 chambers inside · about two minutes', skip='Skip', descend='Descend', back='Back', next='Deeper',
  chambers='Chambers of the castle', depth='Chamber {n} of {t}',
  r_gate='Castle Gate', r_prologue='The Old Hall', r_recruit='Recruitment Office', r_spire='Synergy Spire', r_lookout='The Lookout', r_battle='Battlefield', r_hero='The First Hero', r_throne='Throne',
  pro_h='The Demon Lord Returns',
  pro_p='Your castle lies in ruin, your armies all but gone. A greedy king rules the land, hunting down the last demons.\n\nRebuild your forces. Take back what belongs to the Demon Lord.',
  rc_k='Chamber I · Hire your army', rc_h='Haggle. Then sign in blood.',
  rc_p='Every recruit is voiced by an AI that runs offline, on your own PC. In the game you just type. They open high, hide their real price, and lie on their résumé.',
  rc_who='Zane Morr · Warrior · SR', rc_line='5 souls a day! Once you see me fight, you\'ll call it cheap!', rc_turn='Your turn to speak',
  rc_c0='Level 2 and you want 5? Try 3.', rc_c1='Your résumé says your old master died. Did he, though?', rc_c2='I\'ll pay you 40 souls in two days.',
  rc_hire='Hire · Contract', rc_after='Break the contract and they walk. Your army trusts you less, and the next recruits ask for a deposit first.',
  ct_h='Contract', ct_between='Between the Blood Tyrant and Zane Morr', ct_terms='5 souls a day · 40 souls in 2 days', ct_penalty='If a daily wage is missed: Loyalty −5', ct_sign='Sign here with your mouse or finger', ct_clear='Clear', ct_seal='Seal it',
  sp_k='Chamber II · Make them stronger', sp_h='Three become one.', sp_p='Fuse three demons into a stronger one. Wake their hidden classes. The gear you give them shows up on their blocky bodies.', sp_fuse='Fuse', sp_awaken='Awaken',
  lo_k='Chamber III · Conquer', lo_h='Take one road. Lose the rest.', lo_p='March your army across a voxel world. Take a place and every other road on that tier is gone for good. What you conquer becomes your land.', lo_march='March',
  lo_tiers_h='11 difficulties. 11 different worlds.', lo_tiers_p='Climb the ladder and the land changes: winter, villages on fire, a blood moon, and worse.',
  bt_k='Chamber IV · Fight', bt_h='Set the line. Watch it explode.', bt_p='Auto-battles with close-ups, slow motion, screen-shattering finishers and TRIPLE KILLs. Every chapter has its own battlefield.', bt_go='Battle!',
  bt_boss_p='The holy city sends its champions. Bosses come in phases, and the last one sits on a golden throne.', bt_boss='Face the boss',
  hr_k='Chamber V · The one who remembers', hr_h='She remembers every run.', hr_p='One hero carries her memory from run to run: how many times you\'ve met, who won, and how she feels about it.', hr_q='Lose to her once, and she will bring it up.',
  th_k='Chamber VI · The throne', th_h='Rise.', th_p='The free demo is the whole first chapter. No account, no internet needed.',
  play_demo='Play the free demo', wishlist='Wishlist', steam='View on Steam', wishlist_long='Wishlist on Steam', replay='Back to the gate',
  facts=['AI characters that run offline', 'No subscription', 'Windows', 'Made by one designer'],
  codex_h='Codex', faq_title='Questions',
  pitch='Build an army of demons and conquer a voxel world one road at a time. But first you have to hire them, and every demon has a mind of its own: they haggle over pay, hide their past, take offense, and remember how you treated them. All of it runs on a small AI model inside the game, on your PC.',
  footer='Demon Rising · made by one designer, Jestaz Yao · © 2026',
  alt_recruit='Interviewing a demon recruit in the Recruitment Office', alt_fusion='Three demons fusing into one', alt_map='The voxel world map', alt_battle='A siege battle in Demon Rising', alt_hero='Fighting the First Hero',
  replies=[
   dict(say="Three? ...Fine. Four, and I eat first.", pop='Counter-offer!', shot='', bad=False),
   dict(say="He... retired. Suddenly. Can we talk about pay?", pop='Caught lying!', shot='', bad=True),
   dict(say="They nod. 5 souls a day, 40 souls in 2 days. We have an agreement.", pop='Satisfaction +10', shot='haggle', bad=False),
  ],
  tiers=['Plains', '', '', 'Winter', 'Burning', '', 'Blood moon', '', '', '', 'Collapse'],
 ),
 'zh': dict(
  lang='zh', path='/zh/', other_href='/', other_lang='English', other_code='en', brand='魔王城',
  title='魔王崛起 Demon Rising — 魔将会顶嘴的 Roguelite（离线本地 AI）',
  desc='扮演魔王，招募会讨价还价、会撒谎、会签血契的魔将，对话由在你电脑上离线运行的 AI 驱动。方块风自动战斗、融合、首领战。Steam 免费试玩。',
  tagline='城堡已成废墟。你的魔将，会顶嘴。',
  enter='进入魔王城', demo_short='Steam 免费试玩', codex='魔典', devlog='开发日志',
  hint='▸ 城里有 7 个房间 · 大概两分钟', skip='跳过', descend='往里走', back='返回', next='继续深入',
  chambers='魔王城的房间', depth='第 {n} 间 / 共 {t} 间',
  r_gate='城门', r_prologue='旧大厅', r_recruit='招聘所', r_spire='主塔', r_lookout='瞭望台', r_battle='战场', r_hero='最初的勇者', r_throne='王座',
  pro_h='魔王归来',
  pro_p='你的城堡成了废墟，大军几乎死光。一个贪婪的国王统治着这片土地，四处追杀最后的魔族。\n\n重整兵马，把属于魔王的东西夺回来。',
  rc_k='第一间 · 招兵买马', rc_h='先讨价还价，再签血契。',
  rc_p='每个求职者都由 AI 来说话，这个 AI 离线跑在你自己的电脑上。游戏里你直接打字就行。他们会先开高价、藏着底价、在简历上撒谎。',
  rc_who='赞恩·莫尔 · 战士 · SR', rc_line='一天五个灵魂！等你看过我打架，就会觉得便宜！', rc_turn='轮到你说话',
  rc_c0='才二级就要五个？三个。', rc_c1='简历上说你上一任主人战死了，真的吗？', rc_c2='两天后给你 40 个灵魂。',
  rc_hire='录用 · 立约', rc_after='违约的话，他会走人，整支队伍都不太信你了，下一个来应聘的还会先要押金。',
  ct_h='契约', ct_between='血之暴君 与 赞恩·莫尔', ct_terms='一天 5 灵魂 · 2 天后付 40 灵魂', ct_penalty='少发一天工资：忠诚 −5', ct_sign='用鼠标或手指在这里签名', ct_clear='擦掉', ct_seal='盖血印',
  sp_k='第二间 · 变强', sp_h='三合一。', sp_p='三个魔将融合成更强的一个，唤醒隐藏职业。给他们穿的装备，会真的穿在方块身上。', sp_fuse='融合', sp_awaken='觉醒',
  lo_k='第三间 · 征服', lo_h='选一条路，别的路就没了。', lo_p='带着大军在方块世界里行军。打下一个地方，同一层的其他路就永远断了。打下来的，都是你的地盘。', lo_march='行军',
  lo_tiers_h='11 个难度，11 个不一样的世界。', lo_tiers_p='难度越往上，世界变得越厉害：冬天、着火的村子、血月，还有更糟的。',
  bt_k='第四间 · 开打', bt_h='排好阵，看它炸开。', bt_p='自动战斗，有特写、慢动作、震碎屏幕的最后一击，还有三杀大字。每一章都有自己的战场。', bt_go='开战！',
  bt_boss_p='圣城派来了他们的英雄。首领会换阶段，最后一个坐在黄金王座上。', bt_boss='迎战首领',
  hr_k='第五间 · 记得你的人', hr_h='她记得每一局。', hr_p='有一个勇者会把记忆带到下一局：你们见过几次、谁赢了、她心里怎么想。', hr_q='输给她一次，她会一直提。',
  th_k='第六间 · 王座', th_h='崛起吧。', th_p='免费试玩版就是完整的第一章。不用登录，不用联网。',
  play_demo='免费试玩', wishlist='愿望单', steam='去 Steam 看看', wishlist_long='加入 Steam 愿望单', replay='回到城门',
  facts=['离线运行的 AI 角色', '不用订阅', 'Windows', '一个设计师独立制作'],
  codex_h='魔典', faq_title='常见问题',
  pitch='招兵买马，一条路一条路地征服这个方块世界。不过先得把人招进来：每个魔将都有自己的心思，会跟你讨价还价、藏着过去、会记仇，也记得你怎么待过他。这一切都由游戏里一个小小的 AI 模型驱动，就在你自己的电脑上跑。',
  footer='魔王崛起 · 独立设计师 Jestaz Yao 制作 · © 2026',
  alt_recruit='在招聘所面试魔将', alt_fusion='三个魔将融合成一个', alt_map='方块世界地图', alt_battle='守城战', alt_hero='和最初的勇者交战',
  replies=[
   dict(say='三个？……行吧。四个，开饭我先吃。', pop='他还价了！', shot='', bad=False),
   dict(say='他……退休了。突然退的。咱们能聊聊工钱吗？', pop='当场戳穿！', shot='', bad=True),
   dict(say='他点了点头。一天五个灵魂，两天后给 40 个。就这么定了。', pop='满意度 +10', shot='haggle', bad=False),
  ],
  tiers=['原野', '', '', '冬天', '村子在烧', '', '血月', '', '', '', '崩塌'],
 ),
}

FEATURES = {
 'en': [
  ('contract_en', 'Haggle. Then sign in blood.', 'Interview recruits by just typing. Offer "40 souls in two days" and they take it, push back or ask for collateral. Then sign the contract with your own mouse.'),
  ('haggle_en', 'Demons with minds of their own', 'Applicants lie about their level and their past. Underpay your army and they grumble, steal, or walk.'),
  ('kill_en', 'Auto-battles that hit hard', 'Close-ups, slow motion, screen-shattering finishers and TRIPLE KILLs, on a different battlefield for every chapter.'),
  ('boss_en', 'Bosses with a grudge', 'The holy city sends its champions. Every boss has phases; the higher the difficulty, the more you meet.'),
  ('map_en', 'A world to conquer', 'March across a voxel map. Take a place and the other roads on that tier are gone for good.'),
  ('rank_en', 'Fuse. Awaken. Rise.', 'Fuse three demons into one, awaken hidden classes, and gear them up.'),
 ],
 'zh': [
  ('contract_zh', '先讨价还价，再签血契。', '直接打字面试求职者。你说「两天后给你 40 灵魂」，他们会答应、加码，或者要你押点东西。谈妥了用鼠标亲笔签下契约。'),
  ('haggle_zh', '有自己心思的魔将', '求职者会在等级和过去上撒谎。工资给少了，他们会抱怨、偷东西，甚至走人。'),
  ('kill_zh', '有冲击力的自动战斗', '特写、慢动作、震碎屏幕的最后一击、三杀大字，每一章都有自己的战场。'),
  ('boss_zh', '记仇的首领', '圣城派来了英雄。每个首领都会换阶段，难度越高见到的越多。'),
  ('map_zh', '一个等你征服的世界', '在方块地图上行军。占下一个地方，同一层的其他路就永远断了。'),
  ('rank_zh', '融合，觉醒，崛起。', '三个魔将融合成一个，觉醒隐藏职业，再给他们穿上装备。'),
 ],
}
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

esc = lambda s: html.escape(s, quote=True)

def render(lang):
    t = {k: (esc(v) if isinstance(v, str) else v) for k, v in T[lang].items()}
    raw = T[lang]
    t['pro_p'] = esc(raw['pro_p'])
    t['demo'] = esc(DEMO); t['full'] = esc(FULL)
    t['tiers'] = ''.join(f'<figure class="tier"><img src="/shots/tiers/a{i}.webp" alt="Difficulty A{i}" loading="lazy"><figcaption><b>A{i}</b> {esc(n)}</figcaption></figure>' for i, n in enumerate(raw['tiers']))
    t['facts'] = ''.join(f'<li>{esc(f)}</li>' for f in raw['facts'])
    t['path_nodes'] = ''.join(f'<button class="node" aria-label="{esc(raw["r_"+r])}"><img src="/ui/emblem_{EMBLEM[r]}.png" alt=""><span class="tip">{esc(raw["r_"+r])}</span></button>' for r in ROOMS)
    t['features'] = ''.join(f'<article><img src="/img/{img}.webp" alt="{esc(h)}" loading="lazy" width="1280" height="720"><h4>{esc(h)}</h4><p>{esc(p)}</p></article>' for img, h, p in FEATURES[lang])
    icons = ['recruit_office', 'dungeon', 'battle', 'boss', 'war_room', 'armory']
    tabs = [f'<button class="btab{" on" if i == 0 else ""}" data-tab="{i}"><img src="/ui/emblem_{icons[i]}.png" alt="">{esc(h)}</button>' for i, (img, h, p) in enumerate(FEATURES[lang])]
    tabs.append(f'<button class="btab" data-tab="faq"><img src="/ui/emblem_council.png" alt="">{esc(raw["faq_title"])}</button>')
    t['codex_tabs'] = ''.join(tabs)
    pages = [f'<article class="bpage{" on" if i == 0 else ""}" data-page="{i}"><figure class="bshot"><img src="/img/{img}.webp" alt="{esc(h)}" loading="lazy" width="1280" height="720"></figure><h3>{esc(h)}</h3><p>{esc(p)}</p></article>' for i, (img, h, p) in enumerate(FEATURES[lang])]
    pages.append('<article class="bpage" data-page="faq"><h3>' + esc(raw['faq_title']) + '</h3><p class="intro">' + esc(raw['pitch']) + '</p>' + ''.join(f'<div class="qa"><b>{esc(q)}</b><p>{esc(a)}</p></div>' for q, a in FAQ[lang]) + '<p class="small">' + esc(raw['footer']) + '</p></article>')
    t['codex_pages'] = ''.join(pages)
    t['i18n_json'] = json.dumps({'brand': raw['brand'], 'depth': raw['depth'], 'prologue': raw['pro_p'], 'replies': raw['replies']}, ensure_ascii=False).replace('</', '<\\/')
    t['ld'] = json.dumps({"@context": "https://schema.org", "@type": "VideoGame", "name": "Demon Rising", "alternateName": "魔王崛起",
                          "description": raw['desc'], "url": SITE + raw['path'], "image": SITE + "/img/og.jpg", "gamePlatform": "PC", "operatingSystem": "Windows",
                          "applicationCategory": "Game", "genre": ["Roguelite", "Auto battler", "Strategy"], "author": {"@type": "Person", "name": "Jestaz Yao"},
                          "offers": {"@type": "Offer", "url": "https://store.steampowered.com/app/4753210/", "availability": "https://schema.org/PreOrder"}}, ensure_ascii=False)
    t['font_face'] = zh_font_face() if lang == 'zh' else ''
    page = open(os.path.join(SRC, 'page.html'), encoding='utf-8').read()
    page = bust(page)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: str(t[m.group(1)]), page)

def bust(text):
    for f in ('site.css', 'castle.js', 'journey.js'):
        h = hashlib.sha1(open(os.path.join(SRC, f), 'rb').read()).hexdigest()[:8]
        text = text.replace(f'"/{f}"', f'"/{f}?v={h}"')
    return text

def zh_text():
    chars = set()
    def walk(v):
        if isinstance(v, str): chars.update(v)
        elif isinstance(v, dict): [walk(x) for x in v.values()]
        elif isinstance(v, (list, tuple)): [walk(x) for x in v]
    walk(T['zh']); walk(FEATURES['zh']); walk(FAQ['zh'])
    for p in posts_of('zh'): chars.update(p['title'] + p['body'] + p.get('description', ''))
    chars.update('开发日志返回加入愿望单免费试玩')
    return ''.join(sorted(c for c in chars if ord(c) > 0x2000))

def zh_font_face():
    return ('<style>@font-face{font-family:"ArkZH";src:url(/fonts/ark_zh.woff2) format("woff2");font-display:swap}'
            '@font-face{font-family:"HeavyZH";src:url(/fonts/heavy_zh.woff2) format("woff2");font-display:swap}</style>')

def build_zh_fonts():
    text = zh_text(); h = hashlib.sha1(text.encode()).hexdigest()[:12]
    stamp = os.path.join(ROOT, 'fonts', 'zh.hash')
    if os.path.exists(stamp) and open(stamp).read() == h and os.path.exists(os.path.join(ROOT, 'fonts', 'ark_zh.woff2')):
        return
    if not ZH_FONT_SRC:
        print('NOTE: Chinese text changed; set DR_FONT_DIR to rebuild fonts/ark_zh.woff2 + heavy_zh.woff2 (old files kept)'); return
    tf = '/tmp/zh_chars.txt'; open(tf, 'w').write(text)
    for src, dst in (('ark_pixel_12px_zh.ttf', 'ark_zh.woff2'), ('heavy.ttf', 'heavy_zh.woff2')):
        subprocess.run(['pyftsubset', os.path.join(ZH_FONT_SRC, src), '--text-file=' + tf, '--flavor=woff2', '--output-file=' + os.path.join(ROOT, 'fonts', dst)], check=True)
    open(stamp, 'w').write(h)

# ---------- blog ----------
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
        if s.startswith('- '):
            if para: flush()
            lst.append(s[2:]); continue
        if s.startswith('!['): flush(); out.append(inline(s)); continue
        if lst: flush()
        para.append(s)
    flush()
    return '\n'.join(out)

_posts = None
def all_posts():
    global _posts
    if _posts is None:
        _posts = []
        pdir = os.path.join(ROOT, 'posts')
        for f in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
            if not f.endswith('.md'): continue
            raw = open(os.path.join(pdir, f), encoding='utf-8').read()
            m = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S)
            meta = {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)}
            meta['slug'] = f[:-3]; meta['body'] = m.group(2)
            _posts.append(meta)
        _posts.sort(key=lambda p: p.get('date', ''), reverse=True)
    return _posts
posts_of = lambda lang: [p for p in all_posts() if p.get('lang', 'en') == lang]

def shell(lang, title, desc, path, inner, image='/img/og.jpg', ld=''):
    t = T[lang]
    ff = zh_font_face() if lang == 'zh' else ''
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/img/icon.png"><meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{SITE}{image}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/site.css?v={hashlib.sha1(open(os.path.join(SRC, 'site.css'), 'rb').read()).hexdigest()[:8]}">{ff}{ld}</head><body class="blog lang-{lang}">
<header class="topbar"><a class="brand" href="{t['path']}">Demon Rising</a><nav><a class="mini" href="/blog/">{esc(t['devlog'])}</a>
<a class="mini red" href="{esc(FULL)}&amp;utm_medium=blog_nav" rel="noopener">{esc(t['wishlist'])}</a></nav></header>
{inner}
<footer class="foot"><p>{esc(t['footer'])}</p></footer></body></html>'''

def cta(lang):
    t = T[lang]
    return (f'<div class="cta-box"><div class="ctas">'
            f'<a class="gbtn gbtn-main" href="{esc(DEMO)}&amp;utm_medium=blog_post" rel="noopener"><img src="/ui/btn_skull.png" alt="" class="gbtn-skull">{esc(t["play_demo"])}</a>'
            f'<a class="gbtn gbtn-second" href="{esc(FULL)}&amp;utm_medium=blog_post" rel="noopener">{esc(t["wishlist_long"])}</a></div></div>')

def main():
    build_zh_fonts()
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'zh'))
    for d in ('img', 'shots', 'ui', 'fonts'):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(OUT, d), ignore=shutil.ignore_patterns('*.txt', '*.hash', 'src'))
    for lic in ('ark_pixel_OFL.txt', 'lilita_one_OFL.txt'): shutil.copy(os.path.join(ROOT, 'fonts', lic), os.path.join(OUT, 'fonts'))
    for f in ('site.css', 'castle.js', 'journey.js'): shutil.copy(os.path.join(SRC, f), OUT)
    for f in os.listdir(os.path.join(ROOT, 'static')): shutil.copy(os.path.join(ROOT, 'static', f), OUT)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(render('en'))
    open(os.path.join(OUT, 'zh', 'index.html'), 'w', encoding='utf-8').write(render('zh'))
    posts = all_posts()
    os.makedirs(os.path.join(OUT, 'blog'))
    for p in posts:
        lang = p.get('lang', 'en'); path = f'/blog/{p["slug"]}/'
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p.get('description', ''), "datePublished": p.get('date', ''), "author": {"@type": "Person", "name": "Jestaz Yao"}, "image": SITE + p.get('image', '/img/og.jpg'), "mainEntityOfPage": SITE + path}, ensure_ascii=False) + '</script>'
        inner = (f'<article class="post"><h1>{esc(p["title"])}</h1><div class="meta">{p.get("date","")} · Jestaz Yao</div>'
                 f'{md(p["body"])}{cta(lang)}<p><a href="/blog/">← {esc(T[lang]["devlog"])}</a></p></article>')
        d = os.path.join(OUT, 'blog', p['slug']); os.makedirs(d)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(shell(lang, p['title'] + ' — Demon Rising', p.get('description', ''), path, inner, p.get('image', '/img/og.jpg'), ld))
    items = ''.join(f'<a class="item" href="/blog/{p["slug"]}/"><strong>{esc(p["title"])}</strong><span>{p.get("date","")} · {esc(p.get("description",""))}</span></a>' for p in posts)
    inner = f'<section class="blog-list"><h1>Devlog</h1><p class="meta">Notes from building Demon Rising, a roguelite with offline AI characters.</p>{items}</section>'
    open(os.path.join(OUT, 'blog', 'index.html'), 'w', encoding='utf-8').write(shell('en', 'Devlog — Demon Rising', 'Development notes on Demon Rising: local offline AI NPCs, voxel auto-battles and roguelite design.', '/blog/', inner))
    today = datetime.date.today().isoformat()
    urls = [('/', today), ('/zh/', today), ('/blog/', today)] + [(f'/blog/{p["slug"]}/', p.get('date', today)) for p in posts]
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>' for u, d in urls) + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('built', len(posts), 'posts')

if __name__ == '__main__':
    main()
