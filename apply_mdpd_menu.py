from pathlib import Path
import re
p=Path('static/app.js');p.write_text(p.read_text()+'\n'+Path('mdpd_menu.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'\n'+Path('mdpd_menu.css').read_text())
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=restore-sidebar-74',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=restore-sidebar-74',s);p.write_text(s)
