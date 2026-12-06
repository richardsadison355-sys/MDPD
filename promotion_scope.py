"""Promotion request scope for the fictional ACRP department."""
REQUESTERS={'LT','Lieutenant','Police Lieutenant','Captain','Police Captain','Commander','Police Commander','Deputy Chief','Deputy Chief of Police','Assistant Chief','Assistant Chief of Police','Chief','Chief of Police'}
DESTINATIONS={'Probie','Officer','Senior Police Officer'}
def allowed(u):
    return bool(u.get('active') and not u.get('must_change') and not u.get('must_complete_profile') and u.get('level',0)>=4 and u.get('rank') in REQUESTERS)
def destination(value,require):
    require(isinstance(value,str) and value in DESTINATIONS,'Promotion requests are limited to Probie, Officer and Senior Officer. Corporal and higher require the separate command process.',403)
    return value

JUNIOR_ORDER=('Cadet','Probie','Officer','Senior Police Officer')
def higher_junior_rank(current,proposed):
    return current in JUNIOR_ORDER and proposed in DESTINATIONS and JUNIOR_ORDER.index(proposed)>JUNIOR_ORDER.index(current)
