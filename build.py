# data/ の中身から公開用ファイル(_site/)を作る
import json,re,shutil,os,html,datetime
load=lambda p:json.load(open(p,encoding='utf-8'))
read=lambda p:open(p,encoding='utf-8').read()
C=load('data/items.json'); STEPS=load('data/steps.json'); SITE=load('data/site.json')
BASE=SITE['url']; NAME=SITE['name']; esc=html.escape
def write(p,s):
    p='_site/'+p; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(s)
shutil.rmtree('_site',ignore_errors=True); shutil.copytree('v','_site/v')
# 番号は 段→行→列 の順
ALL=[]
for y in range(4):
    for r in range(max(len(c[2][y]) for c in C)):
        for col in C:
            if r<len(col[2][y]): ALL.append((len(ALL)+1,col[2][y][r],col[0],col[1],y+1))
TITLE=f'{NAME}｜After Effectsの動き{len(ALL)}種の作り方'
DESC=f'After Effectsの動き{len(ALL)}種類を表にまとめた{NAME}。動画の見本と、初心者向けの作り方がわかります。'
def head(title,desc,path):
    v=SITE.get('google_verification')
    return (f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n<link rel="canonical" href="{BASE}{path}">\n'
      f'<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">\n<meta property="og:url" content="{BASE}{path}">\n<meta property="og:type" content="website">\n'
      +(f'<meta name="google-site-verification" content="{esc(v)}">\n' if v else ''))
links=''.join(f'<li><a href="/motion/{i}/">{esc(e[1])}の作り方</a></li>' for i,e,*_ in ALL)
INDEX=f'<details class="all" style="margin:24px 0"><summary>作り方の一覧（全{len(ALL)}）</summary><ul>{links}</ul></details>'
ME='<p><a style="display:inline-block;color:inherit;text-decoration:none;border:1px solid rgba(128,128,128,.55);border-radius:999px;padding:12px 22px;font-size:14px" href="https://lzuna0032-design.github.io/izuna.github.io/">作った人のサイト</a></p>'; INDEX+=ME
def app(src,kind):
    s=read(f'src/{src}.html')
    s=s.replace('/*__C__*/',json.dumps(C,ensure_ascii=False,separators=(',',':'))).replace('/*__STEPS__*/',json.dumps(STEPS,ensure_ascii=False,separators=(',',':')))
    s=s.replace('"v/"+i+".mp4"',f'"/v/{kind}/"+i+".mp4"').replace('モーション元素表 スマホ版',NAME).replace('モーション元素表',NAME)
    s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
    s=re.sub(r'最終更新日：[^<]*',lambda m:'最終更新日：'+SITE['updated'],s)
    extra=head(TITLE,DESC,'/')
    if kind=='pc':
        extra+=(f'<link rel="alternate" media="only screen and (max-width:640px)" href="{BASE}/sp/">\n'
          '<script>if(matchMedia("(max-width:640px)").matches)location.replace("/sp/"+location.hash)</script>\n')
    s=re.sub(r'<title>.*?</title>\n?',lambda m:extra,s,count=1)
    return s
pc=app('pc','pc'); pc=pc.replace('</main>',INDEX+'\n</main>'); write('index.html',pc)
sp=app('sp','sp')
sp=sp.replace('id="items"></div>','id="items"></div>'+INDEX)
assert 'class="all"' in sp, 'スマホ版の一覧の場所が見つからない'
write('sp/index.html',sp)
CSS='body{margin:0;padding:20px 16px 40px;background:#10141c;color:#e9edf5;font:16px/1.8 -apple-system,"Hiragino Sans",sans-serif}main{max-width:720px;margin:auto}a{color:#8ab4ff}video{width:100%;border-radius:10px;display:block}h1{font-size:24px}li{margin:8px 0}li b{display:block}nav{display:flex;justify-content:space-between;gap:12px;margin-top:24px}'
for k,(i,e,col,color,y) in enumerate(ALL):
    ol=''
    for t in STEPS[str(i)]:
        a,sep,b=t.partition('：'); ol+=f'<li><b>{esc(a)}</b>{esc(b)}</li>' if sep else f'<li>{esc(t)}</li>'
    prev=ALL[k-1] if k else None; nxt=ALL[k+1] if k+1<len(ALL) else None
    nav=(f'<a href="/motion/{prev[0]}/">← {esc(prev[1][1])}</a>' if prev else '<span></span>')+(f'<a href="/motion/{nxt[0]}/">{esc(nxt[1][1])} →</a>' if nxt else '')
    write(f'motion/{i}/index.html',f'<!DOCTYPE html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
      +head(f'{e[1]}の作り方（After Effects）｜{NAME}',f'After Effectsで「{e[1]}」を作る手順。{e[2]}',f'/motion/{i}/')
      +f'<style>{CSS}</style></head><body><main>\n<p><a href="/">← {NAME}にもどる</a></p>\n<h1>{esc(e[1])}の作り方（After Effects）</h1>\n'
      f'<p style="color:{color}">{esc(col)}の列・{y}段目</p>\n<video src="/v/sp/{i}.mp4" autoplay loop muted playsinline controls></video>\n<p>{esc(e[2])}</p>\n'
      f'<h2>手順</h2>\n<p><small>最初のコンポを作った直後の画面から始めます。Windowsは Command→Ctrl、Option→Alt。</small></p>\n<ol>{ol}</ol>\n<nav>{nav}</nav>\n</main></body></html>\n')
_=[write(p[6:],read(p).replace('</main>',ME+'</main>')) for p in __import__('glob').glob('_site/motion/*/index.html')]
urls=['/']+[f'/motion/{i}/' for i,*_ in ALL]
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{u}</loc></url>' for u in urls)+'</urlset>\n')
write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
write('.nojekyll','')
print('pages',len(urls))
