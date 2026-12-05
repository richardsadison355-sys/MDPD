import sqlite3
from contextlib import contextmanager
from unittest.mock import patch
import division_strike_notice as n
from division_center import DIVISIONS
c=sqlite3.connect(':memory:')
c.executescript("""CREATE TABLE discipline(id INTEGER PRIMARY KEY,user_id INTEGER,kind TEXT,expires INTEGER);
CREATE TABLE discord_links(user_id INTEGER,discord_id TEXT);
CREATE TABLE users(id INTEGER PRIMARY KEY,active INTEGER);
INSERT INTO users VALUES(1,1),(2,1);
INSERT INTO discord_links VALUES(1,'123456789012345678'),(2,'123456789012345679');
INSERT INTO discipline VALUES(1,1,'Strike',9999),(2,1,'Warning',9999),(3,2,'Strike',9999);""")
@contextmanager
def db():
    with c:yield c
with db() as conn:
    n.enqueue(conn,1,1);n.enqueue(conn,1,1);n.enqueue(conn,3,2)
roles=[{'id':'1','name':'★》Miami-Dade Police Department《★','position':20},{'id':'2','name':'—— MDPD Division’s ——','position':1},{'id':'3','name':DIVISIONS['k9'][1],'position':5}]
def member(uid,**kw):return {'roles':['3'] if uid.endswith('8') else [],'user':{}}
with patch.object(n.discord_auth,'member',side_effect=member),patch.object(n.discord_auth,'role_catalog',return_value=roles),patch.object(n.discord_auth,'bot',side_effect=[{'id':'123456789012345680'},{'id':'123456789012345681'}]) as bot:
    n.deliver(db,100)
    assert bot.call_count==2 and 'Careful' in bot.call_args.kwargs['data']['content']
    n.deliver(db,101)
    assert bot.call_count==2
assert c.execute('SELECT delivered FROM division_notice_queue WHERE strike_id=1').fetchone()==(1,)
assert c.execute('SELECT delivered FROM division_notice_queue WHERE strike_id=3').fetchone()==(0,)
print('Private strike notice queue and delivery tests passed.')
