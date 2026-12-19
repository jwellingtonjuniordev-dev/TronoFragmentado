"""Public ground items, guild registry and bounded, session-only chat."""
import social
import copy
import json
import math
import sqlite3
import time
from contextlib import closing

REGISTRY = (780, 290)
GUIDES = {
    REGISTRY: ('Mira', 'Aqui podes fundar uma guilda. Usa F6 junto de mim.'),
    (350,300): ('Tessa', 'Prime E para falar comigo ou abre F4 para consultar a campanha.'),
    (550,310): ('Ferreiro', 'Prime E para escolher a forja, melhorias ou loja.'),
    (665,310): ('Bento', 'Usa B para abrir o armazém.'),
    (980,320): ('Halen', 'Abre F4 para consultar os materiais da ponte.'),
    (490,730): ('Elira', 'Abre F4 para escolher o juramento e ver a tua facção.'),
}


def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS guilds (key TEXT PRIMARY KEY, title TEXT, founder TEXT UNIQUE)')
    db.execute('CREATE TABLE IF NOT EXISTS ground (id INTEGER PRIMARY KEY, x REAL, y REAL, item TEXT, gear TEXT)')


def ground(path):
    with closing(sqlite3.connect(path)) as db:
        return dict(type='ground',items=[dict(x=x,y=y,item=item) for x,y,item in
                    db.execute('SELECT x,y,item FROM ground ORDER BY id')])


def near(p,xy):
    return math.hypot(p['x']-xy[0],p['y']-xy[1])


def allocate(p, points):
    primary = {'Guerreiro':'forca','Mago':'inteligencia','Arqueiro':'destreza'}[p['combat_class']]
    stats = p['attributes']
    for i in range(min(points,5000)):
        preferred = [primary,'vitalidade',primary,'agilidade',primary][i%5]
        key = next((k for k in [preferred,*stats] if stats[k]<1000),None)
        if not key:
            break
        stats[key] += 1


def transact(game,p,msg):
    # Work on a copy until both the character and the public record commit.
    q = copy.deepcopy(p)
    with closing(sqlite3.connect(game.DB_PATH)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        if msg['type']=='guild':
            title = ' '.join(str(msg.get('name','')).split())
            if near(p,REGISTRY)>80:
                return 'Procura Mira no registo de guildas (780, 290).'
            if p['guild']:
                return 'Já fundaste '+p['guild']+'.'
            if not (3<=len(title)<=24 and title.replace(' ','').isalnum()):
                return 'Usa 3 a 24 caracteres, apenas letras, números e espaços.'
            if not db.execute('INSERT OR IGNORE INTO guilds VALUES(?,?,?)',
                              (title.casefold(),title,p['name'])).rowcount:
                return 'Nome de guilda indisponível.'
            q['guild']=title
            result = 'Guilda fundada · '+title
        elif msg['type']=='drop':
            item = str(msg.get('item',''))
            if q['inventory'].get(item,0)<1 or item==q.get('subclass_tool'):
                return 'Item indisponível ou em uso.'
            if db.execute('SELECT count(*) FROM ground').fetchone()[0]>=250:
                return 'Chão cheio. Recolhe um item primeiro.'
            gear = None
            if item in game.ITEMS:
                gear = game.gear_take(q,item,str(msg.get('gear_id','')))
                if not gear:
                    return 'Equipamento indisponível.'
            q['inventory'][item]-=1
            if not q['inventory'][item]:
                del q['inventory'][item]
            db.execute('INSERT INTO ground(x,y,item,gear) VALUES(?,?,?,?)',
                       (p['x'],p['y'],item,json.dumps(gear)))
            result = 'No chão · '+item
        else:
            row = db.execute('''SELECT id,item,gear,(x-?1)*(x-?1)+(y-?2)*(y-?2) AS d
                                FROM ground ORDER BY d,id DESC LIMIT 1''',(p['x'],p['y'])).fetchone()
            if not row or row[3]>55**2:
                return 'Nenhum item ao alcance.'
            idx,item,gear,_ = row
            db.execute('DELETE FROM ground WHERE id=?',(idx,))
            q['inventory'][item]=q['inventory'].get(item,0)+1
            game.gear_put(q,json.loads(gear))
            result = 'Recolhido · '+item
        game.write_character(db,q)
    p.update(q)
    return result


async def chat(game,p,msg):
    now = time.monotonic()
    if now-p.get('_chat_at',-1)<0.6:
        return
    p['_chat_at']=now
    text = ' '.join(str(msg.get('text','')).split())
    channel = msg.get('channel')
    if not text or len(text)>160 or not text.isprintable():
        return
    recipients = [p]
    sender = p['name']
    if channel=='Mundial':
        recipients = [q for q in game.players.values() if q.get('name')]
    elif channel in ('Amigo','Grupo'):
        target = str(msg.get('target','')).strip().casefold()
        other = game.party.partner(game.players,p) if channel=='Grupo' else next(
            (q for q in game.players.values() if q.get('name') and q['name'].casefold()==target),None)
        if not other or other is p or social.blocked(p,other):
            sender,text = 'Sistema','Sem dupla ativa.' if channel=='Grupo' else 'Destinatário indisponível.'
        else:
            recipients.append(other)
    elif channel=='NPC':
        xy = min(GUIDES,key=lambda point:near(p,point))
        sender,text = GUIDES[xy] if near(p,xy)<=90 and not game.expedition(p) and not p.get('dungeon_active') else ('Sistema','Aproxima-te de um NPC.')
    else:
        return
    for q in recipients:
        if social.blocked(p,q):
            continue
        label = sender
        if channel=='Amigo' and q is p and len(recipients)>1:
            label = 'Para '+recipients[1]['name']
        await game.send(q['id'],dict(type='chat',channel=channel,sender=label,text=text))
