"""Social state belongs to a character. Only invitations are session-local."""
import time

FOUNDER = 'Fundador'
OFFICER = 'Oficial'
MEMBER = 'Membro'


def role(p):
    # Before guild invitations, every existing guild field denoted its founder.
    return p['social'].get('role',FOUNDER) if p.get('guild') else ''


def blocked(a,b):
    return any(y['name'] in x.get('social',{}).get('blocked',[]) for x,y in ((a,b),(b,a)))


def invitation(players,p):
    invite = p.get('_guild_invite',{})
    leader = players.get(invite.get('id'))
    if (leader and invite['until']>time.monotonic() and not p['guild']
            and leader['name']==invite['name'] and leader['guild']==invite['guild']
            and role(leader) in (FOUNDER,OFFICER) and not blocked(p,leader)):
        return leader


def panel(players,p):
    leader = invitation(players,p)
    online = {q['name'] for q in players.values() if q.get('name') and not blocked(p,q)}
    contacts = p['social'].get('contacts',[])
    return dict(type='social',guild=p['guild'],role=role(p),contacts=contacts,
                online=[x for x in contacts if x in online],
                blocked=p['social'].get('blocked',[]),
                invite=leader['guild']+' · '+leader['name'] if leader else '')


def change(players,p,action,target,save):
    data = p['social']
    if action=='view':
        return '',None
    if action in ('accept','decline'):
        leader = invitation(players,p)
        p.pop('_guild_invite',None)
        if not leader:
            return 'Convite ausente ou expirado.',None
        if action=='decline':
            return 'Convite recusado.',None
        p['guild'] = leader['guild']
        data['role'] = MEMBER
        save(p)
        return 'Entraste em '+p['guild']+'.',leader
    if action=='leave':
        if role(p) not in (MEMBER,OFFICER):
            return 'Apenas membros e oficiais podem sair.',None
        p['guild']=''
        data.pop('role',None)
        save(p)
        return 'Saíste da guilda.',None
    if action in ('remove','unblock'):
        names = data.get('contacts' if action=='remove' else 'blocked',[])
        name = next((x for x in names if x.casefold()==target.casefold()),None)
        if not name:
            return 'Nome ausente da lista.',None
        names.remove(name)
        save(p)
        return 'Lista atualizada.',None
    q = next((q for q in players.values() if q.get('name') and q['name'].casefold()==target.casefold()),None)
    if not q or q is p:
        return 'Indica outro herói online.',None
    name = q['name']
    if action in ('add','block'):
        if action=='add' and blocked(p,q):
            return 'Contacto indisponível.',None
        names = data.setdefault('contacts' if action=='add' else 'blocked',[])
        if name in names or len(names)>=50:
            return 'Já consta da lista ou atingiste 50 nomes.',None
        names.append(name)
        if action=='block' and name in data.get('contacts',[]):
            data['contacts'].remove(name)
        save(p)
        return 'Lista atualizada.',None
    if action=='invite':
        if role(p) not in (FOUNDER,OFFICER) or q['guild'] or blocked(p,q) or invitation(players,q):
            return 'Convite indisponível.',None
        q['_guild_invite']=dict(id=p['id'],name=p['name'],guild=p['guild'],until=time.monotonic()+120)
        return 'Convite enviado por dois minutos.',q
    if action in ('promote','demote'):
        expected = MEMBER if action=='promote' else OFFICER
        if role(p)!=FOUNDER or p['guild']!=q['guild'] or role(q)!=expected:
            return 'Sem permissão ou cargo incompatível.',None
        q['social']['role']=OFFICER if action=='promote' else MEMBER
        save(q)
        return 'Cargo atualizado.',q
    return 'Ação indisponível.',None
