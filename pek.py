"""Локальный PoC. Разбор текста выполняет Codex по .agents/skills/pek/SKILL.md."""
import hashlib
import json
import re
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
    (team / 'diagrams').mkdir(exist_ok=True)
    model = team / 'knowledge.json'
    if not model.exists():
        model.write_text('{"nodes":[],"links":[],"diagrams":[]}\n', encoding='utf-8')
    return True


AREAS = ('Business', 'Domain', 'Architecture', 'Technical')
MERMAID_BLOCK = re.compile(
    r'^[ ]{0,3}(?P<fence>`{3,}|~{3,})[ \t]*mermaid[ \t]*\n(.*?)^[ ]{0,3}(?P=fence)[ \t]*$',
    re.MULTILINE | re.IGNORECASE | re.DOTALL)


def load_knowledge(team, facts):
    """Enrich a dashboard copy only. Text files remain the source of truth."""
    path = team / 'knowledge.json'
    if path.is_symlink() or (team / 'diagrams').is_symlink():
        sys.exit('Используй локальные файлы модели, без символических ссылок.')
    model = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    if not isinstance(model, dict) or any(
            not isinstance(model.get(k, []), list) or not all(isinstance(item, dict) for item in model.get(k, []))
            for k in ('nodes', 'links', 'diagrams')):
        sys.exit('В knowledge.json нужны списки объектов nodes, links и diagrams.')
    ids, evidence = set(), {f['id'] for f in facts}
    nodes, links, diagrams = (model.get(k, []) for k in ('nodes', 'links', 'diagrams'))

    def require(record, fields):
        for key in fields.split():
            if not isinstance(record.get(key), str) or not record[key].strip():
                sys.exit(f'В knowledge.json отсутствует поле {key}.')
        refs = record.get('refs')
        if not isinstance(refs, list) or not refs or any(not isinstance(k, str) or k not in evidence for k in refs):
            sys.exit(f'Проверь ссылки на факты в knowledge.json — {record.get("id", fields)}.')

    for node in nodes:
        require(node, 'id area kind name description')
        if node['id'] in ids or node['area'] not in AREAS:
            sys.exit(f'Проверь id и area узла {node["id"]}.')
        ids.add(node['id'])
    for link in links:
        require(link, 'from to label')
        if not {link['from'], link['to']} <= ids:
            sys.exit(f'Неизвестный узел в связи {link["label"]}.')
    folder = team / 'diagrams'
    files = {f.name: f for f in folder.iterdir()
             if not f.is_symlink() and f.is_file() and f.suffix.lower() in {'.mmd', '.mermaid', '.md'}
             and not f.name.startswith('.')} if folder.is_dir() else {}
    registered = set()
    for diagram in diagrams:
        require(diagram, 'title file')
        name = diagram['file']
        if (name not in files or files[name].suffix.lower() == '.md' or name in registered
                or not isinstance(diagram.get('nodes'), list) or any(
                    not isinstance(key, str) or key not in ids for key in diagram['nodes'])):
            sys.exit(f'Проверь файл и узлы диаграммы {name}.')
        registered.add(name)
        diagram['text'] = files[name].read_text(encoding='utf-8-sig').strip()

    def add_markdown(source, origin):
        text = source.read_text(encoding='utf-8-sig')
        for index, match in enumerate(MERMAID_BLOCK.finditer(text), 1):
            line = text.count('\n', 0, match.start(2)) + 1
            refs = [f['id'] for f in facts if origin == 'inbox' and f['source'] == source.name
                    and (f['quote'] in match[0] or match[2].strip() in f['quote'])]
            related = [n['id'] for n in nodes if set(n['refs']).intersection(refs)]
            diagrams.append(dict(title=f'{source.stem} · {index}', file=f'{origin}/{source.name}:{line}',
                                 text=match[2].strip(), nodes=related, refs=refs))

    for name in sorted(files.keys() - registered):
        source = files[name]
        if source.suffix.lower() == '.md':
            add_markdown(source, 'diagrams')
        else:
            diagrams.append(dict(title=source.stem, file=name, nodes=[], refs=[],
                                 text=source.read_text(encoding='utf-8-sig').strip()))
    for name in sorted({f['source'] for f in facts if f['source'].lower().endswith('.md')}):
        add_markdown(team / 'inbox' / name, 'inbox')
    for source in sorted((team / 'inbox').iterdir()):
        if (source.suffix.lower() in {'.mmd', '.mermaid'} and not source.is_symlink()
                and source.is_file() and not source.name.startswith('.')):
            diagrams.append(dict(title=source.stem, file=f'inbox/{source.name}', nodes=[], refs=[],
                                 text=source.read_text(encoding='utf-8-sig').strip()))
    return dict(nodes=nodes, links=links, diagrams=diagrams)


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
    data['knowledge'] = load_knowledge(team, data['facts'])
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
        prefix = '' if base == ROOT else '../'
        page = (ROOT / 'template.html').read_text(encoding='utf-8')
        page = page.replace('__PEK_ASSETS__', prefix).replace('__DATA__', payload)
        (base / 'dashboard.html').write_text(page)
        (team / 'sources.json').write_text(json.dumps(used, ensure_ascii=False, indent=2, sort_keys=True)+'\n')
        print((base / 'dashboard.html').as_uri())
    print(data['title'], '·', data['goal'])
    knowledge = data['knowledge']
    print('Product Knowledge ·', ' · '.join(f'{area} {sum(n["area"] == area for n in knowledge["nodes"])}'
                                          for area in AREAS), '· Mermaid', len(knowledge['diagrams']))
    for f in data['facts']:
        print(f"{f['id']}  {f['layer']} · {f['value']} · {f['meaning']} [{f['status']}]  {f['source']}:{f['lines']}")
    if not any(f['layer']=='AS-IS' for f in data['facts']):
        print('AS-IS пока не подтверждён.')
    for item in data['reviews']:
        print('→',item['question'],item['next'],item['refs'])
    print('Inbox · ожидают разбора в Codex —', ', '.join(pending) or 'нет')


if __name__ == '__main__':
    main()
