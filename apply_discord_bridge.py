from pathlib import Path
p=Path('app.py')
s=p.read_text()
needle='        path=urlparse(self.path).path\n'
assert s.count(needle)==1
s=s.replace(needle,needle+'        import mdpd_discord\n        if mdpd_discord.handle(self,method,path,db,ROLE_LEVELS):\n            return\n',1)
p.write_text(s)
