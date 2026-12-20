"""Локальный PoC. Разбор текста выполняет Codex по .agents/skills/pek/SKILL.md."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAM = ROOT / 'team'
INBOX = TEAM / 'inbox'
LOCK = TEAM / 'sources.json'
LAYERS = {'AS-IS','AS-DOCUMENTED','AS-IMPLEMENTED','AS-OBSERVED','TO-BE','PROPOSED'}


def snapshot():
    data = json.loads((TEAM / 'initiative.json').read_text())
    known = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    files = {f.name: f for f in INBOX.iterdir() if f.suffix.lower() in {'.md','.txt'}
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
    mode = sys.argv[1:] or ['status']
    if mode not in (['sync'], ['status']):
        sys.exit('python3 pek.py [sync|status]')
    data, used, pending = snapshot()
    if mode == ['sync']:
        payload = json.dumps(data, ensure_ascii=False).replace('<',r'\u003c')
        page = (ROOT / 'template.html').read_text().replace('__DATA__', payload)
        (ROOT / 'dashboard.html').write_text(page)
        LOCK.write_text(json.dumps(used, ensure_ascii=False, indent=2, sort_keys=True)+'\n')
        print((ROOT / 'dashboard.html').as_uri())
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
