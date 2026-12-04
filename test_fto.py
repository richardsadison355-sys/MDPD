import sqlite3,fto,json
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
fto.migrate(c);fto.migrate(c)
levels={'Cadet':1,'Police Officer':2,'Captain':5}
cadet={'id':1,'rank':'Cadet','level':1};officer={'id':2,'rank':'Police Officer','level':2};captain={'id':3,'rank':'Captain','level':5}
assert not fto.trainer(c,cadet,levels) and not fto.trainer(c,officer,levels) and fto.trainer(c,captain,levels)
c.execute('INSERT INTO fto_authorizations VALUES(2,3,"now")')
assert fto.trainer(c,officer,levels)
assert fto.eligible({'outcome':'Pass','modules':1,'knowledge':8,'critical':0})
assert not fto.eligible({'outcome':'Retraining','modules':1,'knowledge':10,'critical':0})
assert not fto.eligible({'outcome':'Pass','modules':1,'knowledge':7,'critical':0})
print('FTO migration, authorization and clearance tests passed')
