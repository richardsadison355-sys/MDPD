from pathlib import Path
import ast,re
p=Path('app.py');s=p.read_text()
anchor='import audit_purge\n'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'import promotion_scope\n')
anchor="            require(n>=4); t=target(c,integer(d,'target_id')); require(t['id']!=u['id'] and t['active'],'Select another active member.',400); require_promotion_eligible(c,t['id']); proposed="
assert s.count(anchor)==1,'Promotion creation anchor missing'
s=s.replace(anchor,"            require(promotion_scope.allowed(u),'Lieutenant+ required to request promotions.',403); t=target(c,integer(d,'target_id')); require(t['id']!=u['id'] and t['active'],'Select another active member.',400); require_promotion_eligible(c,t['id']); proposed=")
# Wrap the existing proposed-rank expression, leaving all remaining eligibility and hierarchy checks intact.
tree=ast.parse(s)
matches=[node for node in ast.walk(tree) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='proposed' for t in node.targets) and 'require_promotion_eligible' in s.splitlines()[node.lineno-1]]
assert len(matches)==1,'Unable to locate requested rank assignment'
v=matches[0].value
lines=s.splitlines(keepends=True)
assert v.lineno==v.end_lineno
line=lines[v.lineno-1]
lines[v.lineno-1]=line[:v.col_offset]+'promotion_scope.destination('+line[v.col_offset:v.end_col_offset]+',require)'+line[v.end_col_offset:]
s=''.join(lines)
old="require(proposed in ROLES and ROLE_LEVELS[proposed]>ROLE_LEVELS.get(t['rank'],99) and ROLE_LEVELS[proposed]<=4,'Promotion requests must be to a higher rank through LT.',400)"
assert s.count(old)==1,'Old promotion hierarchy check not found'
s=s.replace(old,"require(proposed in ROLES and promotion_scope.higher_junior_rank(t['rank'],proposed),'Select a higher rank between Probie and Senior Officer.',400)")
anchor="        out['audit_purge']=audit_purge.state(c,u,ROLE_LEVELS,rows,AUDIT_PURGE_TABLE)"
assert s.count(anchor)==1
s=s.replace(anchor,anchor+"\n        out['promotion_scope']={'can_request':promotion_scope.allowed(u),'destinations':sorted(promotion_scope.DESTINATIONS)}")
ast.parse(s);p.write_text(s)
p=Path('static/app.js');s=p.read_text()
anchor="case 'promotion':modal("
assert s.count(anchor)==1
s=s.replace(anchor,"case 'promotion':if(!S.promotion_scope?.can_request){toast('Lieutenant+ required.',true);return;}modal(")
p.write_text(s+'\n'+Path('promotion_scope_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=command-navigation-64',s);p.write_text(s)
