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

assert m.form().count('data-contact-step')==4
assert 'contact-wizard' in m.form() and 'contact-review' in m.form()
assert 'contact-wizard' in m.JS
cmd={**msg,'id':'523456789012345678','content':'-reply Thank you for your inquiry.','message_reference':{}}
assert 'Reply delivered' in m.route_command(c,row,cmd,u,1002)
assert m.route_command(c,row,cmd,u,1002) is None
assert c.execute("SELECT message FROM contact_replies WHERE message_id=?",(cmd['id'],)).fetchone()[0]=='Thank you for your inquiry.'
c.commit()
rid2,key2=m.create(c,data,1003);c.commit()
rid3,key3=m.create(c,data,1003);c.commit()
for tid,notice in [(rid2,'623456789012345678'),(rid3,'723456789012345678')]:
    c.execute("UPDATE contact_tickets SET assignee=?,channel=?,notice=? WHERE id=?",(row['assignee'],row['channel'],notice,tid))
ambiguous={**cmd,'id':'823456789012345678','content':'-reply A private response.'}
assert 'No reply sent' in m.route_command(c,row,ambiguous,u,1004)
assert not c.execute('SELECT 1 FROM contact_replies WHERE message_id=?',(ambiguous['id'],)).fetchone()
explicit={**cmd,'id':'923456789012345678','content':'-reply MDPD-TKT-'+str(rid2)+' Correct ticket.'}
assert 'Reply delivered' in m.route_command(c,row,explicit,u,1004)
assert c.execute('SELECT ticket_id FROM contact_replies WHERE message_id=?',(explicit['id'],)).fetchone()[0]==rid2
print('Four-step ticket wizard, simple Discord command, ambiguity handling and explicit routing checks passed.')
