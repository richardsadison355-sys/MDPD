from pathlib import Path
import json
css=Path('static/style.css')
css.write_text(css.read_text(encoding='utf-8')+'\n'+Path('mdpd_theme.css').read_text(encoding='utf-8'),encoding='utf-8')
p=Path('static/index.html')
s=p.read_text(encoding='utf-8')
assert 'href="/style.css"' in s
assert 'name="theme-color" content="#f4f4f5"' in s
s=s.replace('href="/style.css"','href="/style.css?v=mdpd-green-gold-1"').replace('name="theme-color" content="#f4f4f5"','name="theme-color" content="#123c2a"')
p.write_text(s,encoding='utf-8')
p=Path('static/manifest.webmanifest')
m=json.loads(p.read_text(encoding='utf-8'))
m.update(theme_color='#123c2a',background_color='#f2f5f1')
p.write_text(json.dumps(m,ensure_ascii=False),encoding='utf-8')
