"""Ephemeral pairs tied to live socket IDs. Invitations grant no entry rights."""
import time


def partner(players,p):
    other = players.get(p.get('partner'))
    if other and other.get('partner') == p['id']:
        return other


def options(players,p):
    other = partner(players,p)
    if other:
        return {'disband':f"Sair da dupla com {other['name']} · K no portal para ambos"}
    result = {}
    for pid,q in players.items():
        if q is p or not q['name'] or q.get('partner') or q.get('dungeon_active'):
            continue
        if p.get('invite') == pid and p['until'] > time.monotonic():
            result['accept:'+pid] = 'Aceitar convite de '+q['name']
        else:
            result['invite:'+pid] = 'Convidar '+q['name']
    return result


def disband(players,p):
    other = partner(players,p)
    for member in [p,other]:
        if member:
            member.pop('partner',None)
            member.pop('ready_until',None)
            member['dungeon_active'] = False
    return other


def action(players,p,key):
    if key not in options(players,p):
        return 'Convite indisponível.',None
    if key == 'disband':
        return 'Dupla desfeita.',disband(players,p)
    verb,pid = key.split(':',1)
    other = players[pid]
    if verb == 'invite':
        other.update(invite=p['id'],until=time.monotonic()+60)
        return 'Convite enviado por 60 segundos.',other
    p['partner'],other['partner'] = pid,p['id']
    for member in [p,other]:
        member.pop('invite',None)
    return 'Dupla formada. Ambos devem usar K no portal.',other
