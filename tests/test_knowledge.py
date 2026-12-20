"""Contract between the PEK skill, the text model and the browser."""
import json
from pathlib import Path
import tempfile
import unittest

import pek


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.team = Path(tmp.name) / 'team'
        (self.team / 'inbox').mkdir(parents=True)
        (self.team / 'inbox/source.md').write_text('Example\nThe order is paid.\n')
        self.initiative = {'facts': [dict(id='f', source='source.md', quote='The order is paid.',
                                           layer='AS-DOCUMENTED')], 'reviews': []}
        (self.team / 'initiative.json').write_text(json.dumps(self.initiative))
        self.model = dict(nodes=[
            dict(id='order', area='Domain', kind='Entity', name='Order', description='A purchase', refs=['f']),
            dict(id='pay', area='Business', kind='Process', name='Pay', description='Payment', refs=['f'])],
            links=[{'from':'pay', 'to':'order', 'label':'updates', 'refs':['f']}],
            diagrams=[dict(title='Payment',file='pay.mmd',nodes=['pay','order'],refs=['f'])])
        (self.team / 'diagrams').mkdir()
        (self.team / 'diagrams/pay.mmd').write_text('flowchart LR\nPay --> Order\n')

    def read(self):
        (self.team / 'knowledge.json').write_text(json.dumps(self.model))
        return pek.snapshot(self.team)[0]['knowledge']

    def test_text_diagram_and_links(self):
        data = self.read()
        self.assertIn('Pay --> Order', data['diagrams'][0]['text'])
        self.assertEqual('order', data['links'][0]['to'])
        self.assertNotIn('text',json.loads((self.team/'knowledge.json').read_text())['diagrams'][0])

    def test_old_initiative_keeps_evidence(self):
        data = pek.snapshot(self.team)[0]
        self.assertEqual([],data['knowledge']['nodes'])
        self.assertEqual('f',data['facts'][0]['id'])

    def test_invalid_references_and_paths(self):
        for item,field,value in [
            ('nodes','id','order'),('nodes','area','Other'),('nodes','refs',['absent']),
            ('links','to','absent'),('links','refs',[]),('diagrams','nodes',['ghost']),
            ('diagrams','file','../inbox/source.md'),('diagrams','file','map.svg'),
            ('diagrams','file','unknown.mmd'),('diagrams','refs',['missing'])]:
            with self.subTest(field=field,value=value):
                record = self.model[item][-1]
                old = record[field]
                record[field] = value
                with self.assertRaises(SystemExit):
                    self.read()
                record[field] = old

    def test_markdown_mermaid_and_standalone_files(self):
        (self.team / 'diagrams/process.md').write_text('# Order\n\n```mermaid\nflowchart TD\nA-->B\n```\n\n~~~mermaid\nsequenceDiagram\nA->>B: Ping\n~~~')
        (self.team / 'diagrams/extra.mmd').write_text('stateDiagram-v2\n[*] --> Paid')
        data = self.read()
        self.assertEqual(4,len(data['diagrams']))
        self.assertTrue(any('sequenceDiagram' in d['text'] for d in data['diagrams']))

    def test_inbox_diagrams_follow_source_ingestion(self):
        path = self.team / 'inbox/source.md'
        path.write_text(path.read_text()+'\n```mermaid\nflowchart LR\nA-->B\n```\n')
        (self.team/'inbox/pending.md').write_text('```mermaid\nflowchart LR\nX-->Y\n```')
        diagrams = self.read()['diagrams']
        self.assertEqual(2,len(diagrams))
        self.assertFalse(any('X-->Y' in d['text'] for d in diagrams))

    def test_inbox_mermaid_is_rendered_without_inventing_facts(self):
        (self.team/'inbox/model.mermaid').write_text('classDiagram\nclass Order')
        diagrams = self.read()['diagrams']
        self.assertEqual('inbox/model.mermaid', diagrams[-1]['file'])
        self.assertEqual([], diagrams[-1]['refs'])

    def test_markdown_node_binding_uses_quoted_block(self):
        path = self.team / 'inbox/source.md'
        path.write_text('The order is paid.\n```mermaid\nflowchart LR\nPay-->Order\n```\n')
        self.initiative['facts'][0]['quote'] = 'Pay-->Order'
        (self.team/'initiative.json').write_text(json.dumps(self.initiative))
        diagram = self.read()['diagrams'][-1]
        self.assertEqual(['order', 'pay'], diagram['nodes'])
        self.assertEqual(['f'], diagram['refs'])
