import sqlite3
import mdpd_contact as m
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;m.migrate(c);c.commit()
data={'name':'RP Visitor','category':'General inquiry','subject':'Question','message':'How do I apply for the department?','certify':'yes'}
rid,key=m.create(c,data,1000);c.commit()
assert m.lookup(c,'MDPD-TKT-'+str(rid),key)
assert not m.lookup(c,str(rid),'x'*43)
assert c.execute('SELECT key_hash FROM contact_tickets').fetchone()[0]!=key
c.execute("UPDATE contact_tickets SET assignee='123456789012345678',channel='223456789012345678',notice='323456789012345678' WHERE id=?",(rid,))
row=m.lookup(c,str(rid),key);u={'display_name':'Test Commander','rank':'Police Commander'}
msg={'id':'423456789012345678','author':{'id':row['assignee']},'message_reference':{'message_id':row['notice'],'channel_id':row['channel']},'content':'Please visit recruitment.'}
assert not m.accept_reply(c,row,{**msg,'author':{'id':'999999999999999999'}},u,1001)
assert not m.accept_reply(c,row,{**msg,'message_reference':{}},u,1001)
assert m.accept_reply(c,row,msg,u,1001)
assert not m.accept_reply(c,row,msg,u,1001)
assert 'Please visit recruitment.' in m.ticket(c,row,key)
assert 'Private access key' in m.inbox()
print('Contact ticket private key, verified reply reference and deduplication tests passed.')
