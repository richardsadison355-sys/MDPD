"""Private, opt-in administrative strike notices for linked ACRP personnel."""
import time
import discord_auth
from division_center import match_roles

WARNING = ("MDPD | Office of Command Staff\n"
           "Careful: you have received a disciplinary strike. You may be removed from your division following a disciplinary review. "
           "Please review your personnel file and contact Command Staff. This warning does not automatically remove any division role.")

def init(c):
    c.execute("""CREATE TABLE IF NOT EXISTS division_notice_queue(
       strike_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
       next_attempt INTEGER NOT NULL DEFAULT 0, delivered INTEGER NOT NULL DEFAULT 0)""")

def enqueue(c,strike_id,user_id):
    init(c)
    c.execute("INSERT OR IGNORE INTO division_notice_queue(strike_id,user_id) VALUES(?,?)",(strike_id,user_id))

def deliver(db,now):
    with db() as c:
        init(c)
        c.execute("DELETE FROM division_notice_queue WHERE strike_id NOT IN (SELECT id FROM discipline WHERE kind='Strike' AND expires>?)",(now,))
        jobs=c.execute("""SELECT q.strike_id,l.discord_id FROM division_notice_queue q
         JOIN discord_links l ON l.user_id=q.user_id JOIN users u ON u.id=q.user_id
         WHERE q.delivered=0 AND q.next_attempt<=? AND u.active=1 ORDER BY q.strike_id LIMIT 5""",(now,)).fetchall()
    for strike,uid in jobs:
        with db() as c:
            claim=c.execute("UPDATE division_notice_queue SET next_attempt=? WHERE strike_id=? AND delivered=0 AND next_attempt<=?",(now+600,strike,now))
            if claim.rowcount!=1:continue
        try:
            member=discord_auth.member(str(uid),fresh=True)
            if member.get('user',{}).get('bot'):continue
            allowed,_=match_roles(discord_auth.role_catalog(),member['roles'])
            if not allowed:continue
            channel=discord_auth.bot('/users/@me/channels',method='POST',data={'recipient_id':str(uid)})
            if not discord_auth.snow(channel.get('id')):continue
            receipt=discord_auth.bot('/channels/'+channel['id']+'/messages',method='POST',data={'content':WARNING,'allowed_mentions':{'parse':[]},'nonce':'strike-'+str(strike),'enforce_nonce':True})
            if not discord_auth.snow(receipt.get('id')):continue
            with db() as c:c.execute("UPDATE division_notice_queue SET delivered=1 WHERE strike_id=?",(strike,))
        except discord_auth.DiscordError:
            print('[MDPD] Strike notice delivery unavailable; retry scheduled.',flush=True)

def worker(db):
    while True:
        try:deliver(db,int(time.time()))
        except Exception as exc:print('[MDPD] Strike notice worker: '+type(exc).__name__,flush=True)
        time.sleep(60)
