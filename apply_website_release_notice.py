from pathlib import Path
p=Path('app.py');s=p.read_text()
needle='        path=urlparse(self.path).path\n'
assert s.count(needle)==1
s=s.replace(needle,needle+'        import website_release_notice\n        if website_release_notice.marker(self,method,path): return\n',1)
needle="threading.Thread(target=personnel_unit.worker,args=(db,),daemon=True,name='personnel-ride-notice').start();"
assert s.count(needle)==1
s=s.replace(needle,needle+" import website_release_notice; threading.Thread(target=website_release_notice.worker,args=(db,),daemon=True,name='website-release-notice').start();",1)
p.write_text(s)
