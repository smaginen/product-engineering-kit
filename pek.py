"""Локальный PoC. Разбор текста выполняет Codex по .agents/skills/pek/SKILL.md."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAYERS = {'AS-IS','AS-DOCUMENTED','AS-IMPLEMENTED','AS-OBSERVED','TO-BE','PROPOSED'}


def workspace(mode):
    work = ROOT / 'workspace'
    if work.is_symlink():
        sys.exit('Проверь путь workspace. Нужна обычная папка.')
    if work.exists():
        if not (work / 'team/initiative.json').is_file():
            sys.exit('Восстанови workspace/team/initiative.json. Демо оставлено без изменений.')
        return work
    original = ROOT / 'team/initiative.json'
    if mode == 'init' and original.exists() and json.loads(original.read_text()).get('demo'):
        return work
    return ROOT


def initialize(base):
    team = base / 'team'
    path = team / 'initiative.json'
    if path.exists():
        return False
    if (team / 'sources.json').exists() or (base / 'dashboard.html').exists():
        sys.exit('Восстанови team/initiative.json перед продолжением.')
    (team / 'inbox').mkdir(parents=True, exist_ok=True)
    data = dict(title='Новая инициатива', goal='', demo=False, facts=[], reviews=[])
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
    return True


def snapshot(team):
    inbox = team / 'inbox'
    lock = team / 'sources.json'
    data = json.loads((team / 'initiative.json').read_text())
    known = json.loads(lock.read_text()) if lock.exists() else {}
    files = {f.name: f for f in inbox.iterdir() if f.suffix.lower() in {'.md','.txt'}
             and not f.is_symlink() and f.is_file()}
    hashes = {name: hashlib.sha256(f.read_bytes()).hexdigest() for name, f in files.items()}
    for name, checksum in known.items():
        if hashes.get(name) != checksum:
            sys.exit(f'Источник изменён или удалён — {name}. Восстанови оригинал и добавь новую версию отдельно.')
    ids = set()
    used = {}
    for fact in data['facts']:
        name, quote, key = fact['source'], fact['quote'], fact['id']
        if name not in files or key in ids or fact['layer'] not in LAYERS:
            sys.exit(f'Проверь источник, id и layer для {key}.')
        raw = files[name].read_text(encoding='utf-8-sig')
        if not quote.strip() or raw.count(quote) != 1:
            sys.exit(f'{key} — нужна точная, однозначная цитата из {name}.')
        start = raw[:raw.index(quote)].count('\n') + 1
        end = start + quote.count('\n')
        fact['lines'] = str(start) if start == end else f'{start}–{end}'
        fact['label'] = raw.splitlines()[0][:100]
        ids.add(key)
        used[name] = hashes[name]
    if known.keys() - used.keys():
        sys.exit('Пропали ссылки на обработанные источники. Проверь историю.')
    for review in data['reviews']:
        if not review['refs'] or not set(review['refs']) <= ids:
            sys.exit('Вопрос без действительных ссылок на факты.')
    return data, used, sorted(files.keys() - used.keys())


def main():
    args = sys.argv[1:] or ['status']
    if args not in (['init'], ['sync'], ['status']):
        sys.exit('python3 pek.py [init|sync|status]')
    mode = args[0]
    base = workspace(mode)
    team = base / 'team'
    created = mode == 'init' and initialize(base)
    if not (team / 'initiative.json').exists() or not (team / 'inbox').is_dir():
        sys.exit('Проверь team/initiative.json и team/inbox. Для нового проекта выполни init.')
    data, used, pending = snapshot(team)
    print('Demo' if data.get('demo') else 'Project', '·', base)
    if mode == 'sync' or created:
        payload = json.dumps(data, ensure_ascii=False).replace('<',r'\u003c')
        page = (ROOT / 'template.html').read_text().replace('__DATA__', payload)
        (base / 'dashboard.html').write_text(page)
        (team / 'sources.json').write_text(json.dumps(used, ensure_ascii=False, indent=2, sort_keys=True)+'\n')
        print((base / 'dashboard.html').as_uri())
    print(data['title'], '·', data['goal'])
    for f in data['facts']:
        print(f"{f['id']}  {f['layer']} · {f['value']} · {f['meaning']} [{f['status']}]  {f['source']}:{f['lines']}")
    if not any(f['layer']=='AS-IS' for f in data['facts']):
        print('AS-IS пока не подтверждён.')
    for item in data['reviews']:
        print('→',item['question'],item['next'],item['refs'])
    print('Inbox · ожидают разбора в Codex —', ', '.join(pending) or 'нет')


if __name__ == '__main__':
    main()
