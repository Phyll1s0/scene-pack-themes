"""Build a static, path-agnostic Pages site with direct links and optional JS."""
import argparse
from html import escape as e
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from icons import icon as I

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'docs'
REPO = 'https://github.com/Phyll1s0/scene-pack-themes'
APP = 'https://github.com/Phyll1s0/scene-pack'
SUBMIT = REPO + '/issues/new?template=theme.yml'
REPORT = REPO + '/issues/new?template=report.yml'
INSTALL = APP + '#安装景匣'
PHASES = {'dawn':'清晨','day':'白天','dusk':'黄昏','night':'夜晚'}
SURFACES = {'scene':'场景','menu':'主菜单','inventory':'应用图鉴','wheel':'快捷轮盘',
            'atlas':'地图','google':'新标签页','finder':'访达','art':'桌面','lock':'锁屏','unlock':'解锁'}
ROLES = {'desktop':'桌面','bars':'上沿与 Dock','finder':'访达背景','terminal':'终端','apps':'应用配色',
         'items':'文件外观','chrome':'Chrome','lock':'动态锁屏','entry':'解锁动画'}
def pretty(pack):
    size = pack['bytes']
    return f'{size/1e6:.1f} MB' if size >= 1e6 else f'{size/1e3:.1f} KB'

def safe_json(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')

def revision(asset):
    return sha256((WEB / asset).read_bytes()).hexdigest()[:10]


def alternative_name(main, alternate):
    absent=set(main['components']) - set(alternate['components'])
    return {frozenset({'lock','entry'}):'下载原版（无视频）',
            frozenset({'lock'}):'下载不含锁屏版'}.get(frozenset(absent),'下载其他版本')


def check(themes):
    ids=set()
    known = {t['id']:t for t in themes}
    for asset in ('logo.svg', 'harbor.png', 'harbor-32.png'):
        assert (WEB / asset).is_file(), asset
    for t in themes:
        slug=t['id']
        assert re.fullmatch('[a-z][a-z0-9-]{0,40}',slug) and slug not in ids and slug not in {'images','guide','videos','tools'},slug
        ids.add(slug)
        folder=WEB/'images'/slug
        assert t['cover']==f'images/{slug}/card.webp' and (folder/'card.webp').is_file()
        assert t['phase'] in t['phases'] and set(t['phases'])<=set(PHASES)
        assert set(t['previews'])<=set(SURFACES) and t['previews']
        for phase in t['phases']:assert (folder/f'{phase}.webp').is_file()
        if 'scene' in t['previews']:
            maps=json.loads((folder/'controls.json').read_text(encoding='utf-8'))
            for phase in t['phases']:
                for mode in t['previews']:
                    if mode not in ['scene','inventory','menu','wheel','atlas']:continue
                    frame,buttons=maps[f'{phase}-{mode}']
                    assert re.fullmatch('[a-z]+-[a-z]+',frame) and (folder/f'{frame}.webp').is_file()
                    for action,x,y,w,h in buttons:
                        assert action in {*PHASES,*SURFACES,'swap','light'}
                        assert 0<=x<x+w<=1441 and 0<=y<y+h<=811
        for mode in ('google','finder'):
            if mode in t['previews']:assert (folder/f'{mode}.webp').is_file()
        source=t.get('videoSource',slug)
        assert source in known and known[source].get('videoSource',source)==source,source
        for mode,component in [('lock','lock'),('unlock','entry')]:
            assert (mode in t['previews'])==(component in t['download']['components'])
            if mode in t['previews']:
                assert mode in known[source]['previews'] and (WEB/f'videos/{source}-{mode}.mp4').is_file()
        for p in [t['download'],*t['alternatives']]:
            assert re.fullmatch(r'[A-Za-z0-9_-]+\.scenepack',p['file'])
            assert re.fullmatch(re.escape(REPO)+r'/releases/download/[a-zA-Z0-9._-]+/'+re.escape(p['file']),p['url'])
            assert re.fullmatch('[0-9a-f]{64}',p['sha256']) and p['bytes']>0
            assert set(p['components'])<=set(ROLES) and p['components']
        assert t['license'].strip() and t['license']!='local-only'

def shell(title,description,body,home=False,picture='images/fontaine/day.webp',bodyclass=''):
    p='./' if home else '../'
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="referrer" content="no-referrer">
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#fafafa">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self'; base-uri 'none'; object-src 'none'; form-action 'none'">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="https://phyll1s0.github.io/scene-pack-themes/{e(picture)}">
<title>{e(title)}</title>
<link rel="icon" type="image/png" sizes="32x32" href="{p}harbor-32.png">
<link rel="icon" type="image/svg+xml" href="{p}logo.svg?v={revision('logo.svg')}">
<link rel="stylesheet" href="{p}site.css?v={revision('site.css')}">
<script defer src="{p}gallery.js?v={revision('gallery.js')}"></script>
</head>
<body class="{bodyclass}">
<a class="skip" href="#content">跳到正文</a>
<header class="wrap mast">
 <a class="brand" href="{p}" aria-label="景匣主题馆首页"><img src="{p}harbor.png" width="43" height="43" alt="">景匣<span>主题馆</span></a>
 <nav aria-label="主导航">
  <a href="{p}guide/" class="guide-link">{I("book")}使用指南</a>
  <a href="{REPO}" class="source" aria-label="主题馆 GitHub 仓库">{I("github")}<span>GitHub</span></a>
  <a href="{SUBMIT}" class="button dark submit">{I("plus")}投稿<span>主题</span></a>
 </nav>
</header>
<main id="content" class="wrap">{body}</main>
<footer class="wrap">
 <div class="footer-links"><a href="{p}">景匣主题馆</a><a href="{INSTALL}">安装景匣</a><a href="{REPO}/blob/main/NOTICE.md">素材与版权</a><a href="{REPORT}">反馈</a><a href="{p}catalog.json">主题目录 JSON</a></div>
 <p>《原神》《绝区零》主题为非官方同人作品，游戏角色与画面版权归米哈游及相关权利人所有，仅供个人使用，禁止商用。</p>
</footer>
<div id="notice" role="status" aria-live="polite" aria-atomic="true"></div>
</body>
</html>
'''

def time_picker(phases,value,label):
    return '<div class="phase-group" role="group" aria-label="'+label+'">'+''.join(
        f'<button type="button" data-phase="{p}" title="{PHASES[p]}" aria-label="{PHASES[p]}" aria-pressed="{str(p==value).lower()}">{I(p)}<span>{PHASES[p]}</span></button>'
        for p in phases)+'</div>'

def favorite(t):
    name=e(t["title"])
    return f'<button class="save circle" type="button" data-save="{t["id"]}" data-title="{name}" aria-label="收藏{name}" aria-pressed="false" title="收藏">{I("bookmark")}</button>'

def tile(t,p='',filters=False):
    slug=t['id']
    title=e(t['title'])
    keywords=' '.join([t['title'],t['collection'],t['keywords'],*t['tags'],t['author'],slug,t['download']['file'],*[ROLES[k] for k in t['download']['components']]])
    attrs=f'data-keywords="{e(keywords)}" data-category="{e(t["collection"])}" data-theme="{slug}"' if filters else ''
    return f'''<article class="tile" {attrs}>
  <a class="tile-link" href="{p}{slug}/">
    <div class="thumb"><img width="800" height="480" src="{p}{t['cover']}" alt="{e(t['alt'])}" loading="lazy" decoding="async"></div>
    <h3>{title}</h3>
    <p>{e(t["collection"])}<span>·</span>{e(t['tags'][0])}<span>·</span>{pretty(t["download"])}</p>
  </a>
  {favorite(t)}
  <a class="direct circle" href="{t['download']['url']}" download title="下载 {e(t['download']['file'])}" aria-label="下载{title}，{pretty(t['download'])}">{I('download')}</a>
</article>'''

def home(themes):
    picks=[t for t in themes if t['featured']]
    series=list(dict.fromkeys(t['collection'] for t in themes))
    def slide(t,i):
        key=t['id']
        p=t['phase']
        visible='hidden' if i else ''
        loading='loading="lazy"' if i else 'fetchpriority="high"'
        return f'''<article class="slide" data-slide="{key}" data-current="{p}" {visible}>
          <img class="panorama" src="images/{key}/{p}.webp" {loading} alt="{e(t['alt'])}" width="1600" height="992">
          <div class="feature-copy">
            <div class="eyebrow">{I("spark")}本期精选<span></span>{e(t["collection"])}</div>
            <h2 class="{'long' if len(t['title'])>10 else ''}">{e(t["title"])}</h2>
            <p>{e(t['summary'])}</p>
            <div class="actions">
             <a class="button bright open-theme" href="{key}/">预览主题 {I("arrow")}</a>
             <a class="button glass" href="{t['download']['url']}" download>{I("download")}下载主题</a>
            </div>
          </div>
        </article>'''
    filters=''.join(f'<button type="button" data-category-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in series)
    return shell('景匣主题馆 · ScenePack','在网页里切换 Mac 桌面的四个时段，打开菜单和图鉴，下载独立的 .scenepack 主题。',f'''
<h1 class="sr-only">景匣主题馆</h1>
<section class="feature" aria-label="精选主题" aria-roledescription="轮播图">
  <div class="slides" aria-live="polite">{''.join(slide(t,i) for i,t in enumerate(picks))}</div>
  <div class="hero-tools">
   <div class="paging">
    <button type="button" class="circle" data-move="-1" aria-label="上一套精选">{I('back')}</button>
    <span class="page-number"><b id="position">01</b><span>/</span>{len(picks):02d}</span>
    <button type="button" class="circle" data-move="1" aria-label="下一套精选">{I('arrow')}</button>
   </div>
   {time_picker(picks[0]['phases'],picks[0]['phase'],'预览时段')}
  </div>
</section>
<section class="library" id="themes" aria-labelledby="themes-title">
 <div class="toolbar">
   <h2 id="themes-title">主题库<sup id="count" aria-live="polite">{len(themes)}</sup></h2>
   <div class="filters" aria-label="主题分类" role="group">
     <button type="button" data-category-filter="" aria-pressed="true">全部</button>{filters}
     <button type="button" data-category-filter="saved" aria-pressed="false">{I("bookmark")}收藏</button>
   </div>
   <label class="search">{I("search")}<input id="query" placeholder="搜索主题" type="search" aria-label="搜索主题、系列或组件" autocomplete="off" maxlength="80"><kbd>/</kbd></label>
 </div>
 <div class="grid">{''.join(tile(t,filters=True) for t in themes)}</div>
 <div class="empty" hidden><h3>没有找到主题</h3><p></p><button class="button dark reset" type="button">查看全部</button></div>
</section>
<section class="contribute"><div><h2>也来分享你的桌面</h2><p>一份配色、一组图标，或者你做的整个世界。</p></div><a class="button outline" href="{REPO}/blob/main/CONTRIBUTING.md">如何投稿 {I('out')}</a></section>
''',home=True,bodyclass='catalogue')
def detail(t, all_themes):
    key,phase = t['id'],t['phase']
    pkg = t['download']
    views=t['previews']
    art=WEB/'images'/key
    maps = json.loads((art/'controls.json').read_text(encoding='utf-8')) if 'scene' in views else {}
    first = maps[phase+'-scene'][0] if maps else phase
    labels = SURFACES.copy()
    if key in ('roscaelifer','starport'):
        labels.update(menu='频道菜单',inventory='应用仓库')
    if t.get('videoSource',key)=='fontaine':labels.update(unlock='解锁开门',lock='石桥锁屏')
    if key=='roscaelifer':labels['lock']='列车锁屏'
    selector=''.join(f'<button data-view="{v}" aria-pressed="{str(v==views[0]).lower()}">{I("play") if v in ("lock","unlock") else ""}{labels[v]}</button>' for v in views)
    files=[pkg,*t['alternatives']]
    footnotes=''.join(f'<div class="digest"><span>{p["file"]} · {pretty(p)}</span><code>{p["sha256"]}</code><button data-copy="{p["sha256"]}" type="button">{I("copy")}复制 SHA-256</button></div>' for p in files)
    alternatives=''.join(f'<a class="alt-download" href="{a["url"]}" download>{alternative_name(pkg,a)} · {pretty(a)} {I("download")}</a>' for a in t['alternatives'])
    stats=''.join(f'<li>{I("check")}{label}</li>' for role,label in ROLES.items() if role in pkg["components"])
    img=f'../images/{key}/{first}.webp'
    i=all_themes.index(t)
    others=[all_themes[(i+j)%len(all_themes)] for j in range(1,min(4,len(all_themes)))]
    hint='点画面试试菜单和地图。应用仅作示例。' if maps else '切到夜晚，看看桌面和访达的变化。'
    tip='<a class="lock-guide" href="../guide/#lock">首次启用动态锁屏</a>' if 'lock' in views else ''
    note=t['license'] if t['license']!='MIT' else '这套主题采用 MIT 许可。'
    data={'slug':key,'videoSource':t.get('videoSource',key),'phase':phase,'phases':t['phases'],'modes':views,'controls':maps,
          'labels':labels,'time':PHASES,'caption':hint,
          'prev':all_themes[i-1]['id'],'next':others[0]['id']}
    return shell(t['title']+' · 景匣主题馆',t['summary'],f'''
<div class="crumb"><a href="../#themes">{I('back')}主题库</a><span>/</span>{e(t['collection'])}</div>
<div class="heading">
 <div><h1>{e(t['title'])}</h1><p>{e(t['summary'])}</p></div>
 <div class="actions">
  {favorite(t)}
  <button class="circle share" aria-label="复制本页链接" title="复制本页链接" data-share>{I('link')}</button>
  <a class="button dark download" href="{pkg['url']}" download>{I('download')}{"下载完整版" if t["alternatives"] else "下载主题"} <span>{pretty(pkg)}</span></a>
 </div>
</div>
<div class="showcase">
 <div id="inline-stage">
  <section id="stage" aria-label="主题预览">
   <div class="modes" role="group" aria-label="界面">{selector}</div>
   <div class="viewport">
    <img class="screen" alt="{e(t['alt'])}" src="{img}" width="1440" height="810" fetchpriority="high">
    <div class="targets"></div>
    <video hidden muted playsinline preload="none" controls aria-label="无声视频预览"></video>
    <div class="media-fail" hidden><p>预览暂时没有载入</p><button type="button" class="button bright retry">重新载入</button></div>
   </div>
   <div class="screen-tools">
    {time_picker(t['phases'],phase,'场景时段')}
    <span class="video-tag" hidden>无声预览</span>
    <button class="expand" type="button" aria-label="放大预览">{I('expand')}<span>放大</span></button>
    <button class="shrink" type="button" aria-label="退出大图">{I('close')}<span>收起</span></button>
   </div>
   <p class="hint" aria-live="polite">{e(hint)}</p>
  </section>
 </div>
 <aside class="facts">
   <h2>这套主题里有什么</h2>
   <p>{e(t['description'])}</p>
   <ul class="roles">{stats}</ul>
{alternatives}
   <dl>
    <div><dt>制作</dt><dd>{e(t['author'])}</dd></div>
    <div><dt>主题版本</dt><dd>{e(pkg['version'])}</dd></div>
    <div><dt>文件格式</dt><dd>.scenepack · v{e(pkg['format'].split('/')[-1])}</dd></div>
    <div><dt>建议使用</dt><dd>景匣 1.10.3+ · macOS</dd></div>
   </dl>
   <details><summary>文件与校验值</summary>{footnotes}</details>{tip}
   <p class="fine">{e(note)} <a href="{REPO}/blob/main/NOTICE.md">素材说明</a></p>
 </aside>
</div>
<section class="first-time"><h2>第一次使用景匣？</h2><p>安装后双击下载的文件，核对要改的项目，点「一键启用」。</p><a class="guide-link" href="../guide/">使用指南 {I('arrow')}</a></section>
<section class="related"><h2>再逛逛</h2><div class="grid">{''.join(tile(x,'../') for x in others)}</div></section>
<dialog id="lightbox" aria-label="放大预览"></dialog>
<script type="application/json" id="preview-data">{safe_json(data)}</script>
''',picture=t['cover'],bodyclass='detail')

def guide():
    return shell('使用指南 · 景匣主题馆','从安装到导入、保留现有设置和恢复桌面。',f'''
<div class="crumb"><a href="../">{I('back')}主题馆</a></div>
<article class="guide-body">
 <h1>给 Mac 换一套主题</h1>
 <p class="lead">先在网页里试，再决定哪些内容要带回桌面。</p>
 <section><h2>01　安装景匣</h2>
 <p>使用 macOS 14 或更新版本，建议安装景匣 1.10.3 或更新版本。下载主题和浏览预览都不需要登录本站。第一次安装请先看主项目的要求，旧版景匣可能无法识别新的图鉴、频道菜单和锁屏。</p>
 <a class="button dark" href="{INSTALL}">查看 Mac 安装步骤 {I('out')}</a></section>
 <section><h2>02　选主题，试试菜单</h2>
 <p>在主题页切换清晨、白天、黄昏和夜晚。支持场景的主题可以直接点画面中的菜单、地图和轮盘。点「锁屏」或「解锁」看视频，需要时再下载。网页只做预览，不会读取本机应用。</p>
 <a class="guide-image" href="../fontaine/"><img src="../images/fontaine/day-menu.webp" alt="枫丹的主菜单和水道背景" width="1440" height="810"></a>
 <p>收藏会保存在当前浏览器里。清理浏览器数据会移除这份收藏，已经下载的主题包不受影响。</p></section>
 <section><h2>03　打开下载的文件</h2>
 <p>点「下载主题」或「下载完整版」，从 GitHub Releases 下载单个 <code>.scenepack</code> 文件。无需解压。双击文件或将它拖进景匣，在预览里确认哪些项目要改变，点「一键启用」。只想以后再用就点「只收藏」。</p>
 <p>不想换锁屏或开门时，在导入前取消对应勾选。文件外观需要自己指定目标，Chrome 等应用第一次连接可能需要单独确认。应用配色只对已接入的软件生效。</p></section>
 <section id="lock"><h2>第一次启用动态锁屏</h2>
 <p>以<a class="guide-link" href="../liyue/">璃月</a>为例，完整版带石桥锁屏和开门动画，原版两段都不带。两个版本的港口桌面都能按时间换景。想保留自己的片段，可以在预览时取消勾选。</p>
 <p>在 macOS 27 上，景匣会同时更新当前账户的系统墙纸。原本的空闲计时和系统验证会保留。如果预览提示系统尚未载入墙纸，先打开一次「系统设置 → 墙纸」，等系统画面出现后再回到景匣打开主题包。</p>
 <p>可以先取消「动态锁屏」再启用其他项目。其他系统版本请以导入预览给出的支持情况为准。<a class="guide-link" href="../fontaine/?view=lock">看石桥锁屏预览 {I('arrow')}</a></p></section>
 <section><h2>04　切换和恢复</h2>
 <p>从景匣主题库启用另一套主题。在景匣首页点「恢复原貌」可以停用主题效果并保留收藏。解锁动画在 macOS 验证通过之后播放。主题不会接管密码和 Touch ID。</p>
 <a href="../#themes" class="button dark">回到主题库 {I('arrow')}</a></section>
 <section><h2>把自己的作品放进主题馆</h2>
 <p>在景匣里另存主题，确认没有私人信息，并准备一张预览图。用 GitHub 提交作品链接、署名、素材来源和使用范围。核对后再上架。</p>
 <a class="guide-link" href="{REPO}/blob/main/CONTRIBUTING.md">阅读投稿说明 {I('out')}</a></section>
</article>''',bodyclass='guide')

def run():
    args=argparse.ArgumentParser()
    args.add_argument('--check', action='store_true',help='Validate the catalog and detect outdated checked-in HTML.')
    check_only=args.parse_args().check
    data=json.loads((WEB/'catalog.json').read_text(encoding='utf-8'))
    assert data['schema']==1
    themes=data['themes']
    check(themes)
    pages={'':home(themes),'guide':guide(),**{t['id']:detail(t,themes) for t in themes}}
    for route,html in pages.items():
        file=WEB/route/'index.html'
        if check_only:
            if not file.exists() or file.read_text(encoding='utf-8')!=html:
                sys.exit(f'Out of date: {file.relative_to(ROOT)}')
        else:
            file.parent.mkdir(exist_ok=True)
            file.write_text(html,encoding='utf-8')
    print(f'{len(themes)} themes · {len(pages)} pages · {sum(1+len(t["alternatives"]) for t in themes)} packages')

if __name__=='__main__':
    run()
