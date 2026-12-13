"""Per-character online time. Only accumulated durations persist across sessions."""
QUESTS = {
    'quest': 'Caça aos lobos', 'forest_quest': 'Exploração da Floresta',
    'guardian_quest': 'O Selo das Ruínas', 'crypt_quest': 'Ecos da Cripta',
    'bell_echo_quest': 'O Eco do Sino', 'rune_ruins_quest': 'As Pedras que Cantam',
    'rune_watch_quest': 'Vigília das Runas',
}


def current(p):
    for key, label in QUESTS.items():
        if p.get(key) in ('active', 'investigated', 'ready'):
            yield label
    if 0 < p.get('valedouro_marks_step', 0) < 4:
        yield 'Marcas de Valedouro'
    if p.get('dungeon_active'):
        yield 'Cripta · sala ' + str(p['dungeon_run_stage']+1)
    if p.get('dungeon_claimed'):
        story = p['chronicle']
        step = story.get('step',0)
        if step < 3:
            yield ('Q001 · Tessa','Q002 · Halen','Q003 · Elira')[step]
        if story.get('commission') == 'active':
            yield 'Missão de facção'


def count(p, key, amount=1):
    stats = p['journey']
    stats[key] = stats.get(key,0)+amount


def update(p, now):
    if not p.get('name'):
        return
    elapsed = max(0,now-p.get('_last_sample',now))
    p['_last_sample'] = now
    durations = p['journey'].setdefault('durations',{})
    for label in p.get('_tracking',()):
        durations[label] = durations.get(label,0)+elapsed
    p['_tracking'] = tuple(current(p))


def summary(p):
    stats = p['journey']
    lines = completed(p) + [f"{p['name']} · {p['combat_class']} · nível {p['level']} · {p['gold']} ouro",
             f"Poções de vida usadas: {stats.get('heals',0)} · Mana: {stats.get('mana',0)}",
             f"Ouro ganho em contratos: {stats.get('contracts',0)} · Repetições: {stats.get('repeats',0)}",
             'Tempo conectado por objetivo · acumulado desde 1.1.0.8.8']
    for label,seconds in stats['durations'].items():
        minutes,secs = divmod(int(seconds),60)
        marker = ' · em curso' if label in p['_tracking'] else ''
        lines.append(f'{label}   {minutes:02d}:{secs:02d}{marker}')
    return '\n'.join(lines)


def completed(p):
    done = [name for key,name in QUESTS.items() if p.get(key)=='completed']
    for key,label in [('bank_intro_done','Primeiro depósito'),('bank_supply_done','Abastecimento do armazém'),
                      ('dungeon_claimed','Cripta · Velkran')]:
        if p.get(key):
            done.append(label)
    if p.get('valedouro_marks_step',0)>=4:
        done.append('Marcas de Valedouro')
    story = p.get('chronicle',{})
    done.extend(['Q001 · Tessa','Q002 · A ponte de Halen','Q003 · Juramento de Elira'][:story.get('step',0)])
    if story.get('commission')=='done':
        done.append('O último toque' if story.get('faction')=='Vigias do Sino' else 'A ponte de âmbar')
    done.extend(f'{name} × {count}' for name,count in story.get('completed',{}).items())
    return [f'Missões concluídas · {len(done)}',*['✓ '+name for name in done],'']
