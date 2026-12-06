"""Command-authorized maintenance of the fictional ACRP portal audit log."""
import re
from division_center import command_clearance

RANKS={'Police Commander','Commander','Deputy Chief','Deputy Chief of Police','Assistant Chief','Assistant Chief of Police','Chief','Chief of Police'}
def allowed(u,levels):
    # Captain and Commander may share the same numeric access level.
    return command_clearance(u,levels) and u.get('rank') in RANKS
def table_name(table):
    if not isinstance(table,str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',table) or 'audit' not in table.lower() or table=='audit_purge_history':
        raise ValueError('Unexpected audit table.')
    return '"'+table+'"'
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS audit_purge_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,actor_id INTEGER NOT NULL,
        actor TEXT NOT NULL,rank TEXT NOT NULL,reason TEXT NOT NULL,
        deleted_count INTEGER NOT NULL,created TEXT NOT NULL)""")
def state(c,u,levels,rows,table):
    if not allowed(u,levels):return {'allowed':False}
    return {'allowed':True,'count':c.execute('SELECT count(*) FROM '+table_name(table)).fetchone()[0],
            'history':rows(c,'SELECT * FROM audit_purge_history ORDER BY id DESC LIMIT 50',())}
def purge(c,u,d,levels,require,audit,now,table):
    require(allowed(u,levels),'Police Commander+ required.',403)
    require(d.get('confirmation')=='PURGE' and d.get('certify')=='yes','Type PURGE and confirm permanent deletion.',400)
    reason=d.get('reason','')
    require(isinstance(reason,str) and 5<=len(reason.strip())<=1000,'Enter a reason (5–1,000 characters).',400)
    target=table_name(table)
    count=c.execute('DELETE FROM '+target).rowcount
    actor=u.get('display_name') or u.get('fivem') or u.get('username') or 'Command'
    stamp=now()
    rid=c.execute('INSERT INTO audit_purge_history(actor_id,actor,rank,reason,deleted_count,created) VALUES(?,?,?,?,?,?)',(u['id'],actor,u['rank'],reason.strip(),count,stamp)).lastrowid
    audit(c,u,'Audit logs purged','Purge #'+str(rid)+' | '+str(count)+' entries removed')
    return {'number':'PURGE-'+str(rid),'deleted_count':count}
