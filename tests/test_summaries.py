import unittest
from pathlib import Path
from unittest.mock import patch
from app.engine import analyze
from app.summarize import provider_summary_views
from app.engine import parse_transcript

ROOT=Path(__file__).resolve().parents[1]
SAMPLE=(ROOT/'examples/client-integration-meeting.txt').read_text()

class SummaryTests(unittest.TestCase):
    def test_three_styles_and_valid_evidence(self):
        r=analyze(SAMPLE); views=r['summary_views']; ids={x['id'] for x in r['source']}
        self.assertEqual(views['review_status'],'draft')
        self.assertEqual(views['method'],'evidence-linked-template-synthesis')
        for style in ('executive','detailed','quick'):
            self.assertTrue(views[style]);self.assertTrue(all(b['text'] and b['source_ids'] and set(b['source_ids'])<=ids for b in views[style]))
        sizes=[sum(len(b['text']) for b in views[k]) for k in ('quick','executive','detailed')]
        self.assertEqual(sizes,sorted(set(sizes)))
    def test_all_finding_evidence_in_detailed(self):
        r=analyze(SAMPLE); covered={i for b in r['summary_views']['detailed'] for i in b['source_ids']}
        self.assertTrue(all(x['source_id'] in covered for k in ('actions','decisions','risks','questions') for x in r[k]))
        self.assertEqual([len(r[k]) for k in ('actions','decisions','risks')],[7,4,5])
    def test_exec_content(self):
        b={x['title']:x['text'] for x in analyze(SAMPLE)['summary_views']['executive']}
        for term in ('frontend dashboard is complete','authentication module still requires testing','weekly performance report'):
            self.assertIn(term,b['Discussion & progress'])
        for term in ('Redis caching','request throttling','multilingual support','January 10, 2027'):
            self.assertIn(term,b['Decisions'])
        for term in ('cloud credentials','rate limit','backup','budget','5 risks'):
            self.assertIn(term,b['Risks & dependencies'])
        self.assertIn('7 action candidates',b['Next steps']);self.assertIn('7 have an extracted deadline',b['Next steps'])
    def test_negation_conditional_and_no_invented_owner(self):
        r=analyze('Omar: I will not send the invoice.\nSarah: If approved, I will buy equipment.\nPlease review the checklist by Friday.')
        self.assertEqual(len(r['actions']),1);self.assertIsNone(r['actions'][0]['owner'])
        views=r['summary_views']; text=' '.join(b['text'] for b in views['detailed']);self.assertIn('will not send',text);self.assertIn('If approved',text)
        nxt=next(b['text'] for b in views['executive'] if b['title']=='Next steps');self.assertIn('0 have an extracted owner',nxt);self.assertNotIn('Omar will',nxt)
    def test_one_line_no_fabricated_decisions(self):
        r=analyze('Maya: I will send notes tomorrow.');self.assertFalse(r['decisions']);self.assertFalse(r['risks']);text=' '.join(b['text'] for b in r['summary_views']['executive']);self.assertIn('Maya will send notes tomorrow.',text)
    def test_pronouns_preserved(self):
        b=analyze('Maya: I will send my notes by Friday.')['summary_views']['detailed'];self.assertIn('I will send my notes',str(b));self.assertNotIn('Maya will send my notes',str(b))
    def test_short_greeting(self):
        r=analyze('Hello.');self.assertTrue(r['summary_views']['quick'])
    def test_remote_narrative_structure_and_fallback(self):
        raw={'title':'Overview','text':'Amina will send notes.','source_ids':['L001']}; views={k:[raw] for k in ('executive','detailed','quick')};base={'method':'local'};turns=parse_transcript('Amina: I will send notes.')
        self.assertEqual(provider_summary_views(views,turns,base)['method'],'groq-generated-narrative')
        bad={**views,'quick':[{**raw,'source_ids':['L999']}]};self.assertIs(provider_summary_views(bad,turns,base),base)
        self.assertIs(provider_summary_views(None,turns,base),base)
    def test_remote_transport_optional_narrative(self):
        q='I will send notes.';row={'source_id':'L001','quote':q,'text':'send notes'};b={'title':'Next steps','text':'Amina plans to send notes.','source_ids':['L001']};payload={'summary':[row],'actions':[row],'decisions':[],'risks':[],'questions':[],'narrative':{k:[b] for k in ('executive','detailed','quick')}}
        with patch('app.engine.groq_request',return_value=payload):
            r=analyze('Amina: '+q,'groq',True);self.assertEqual(r['summary_views']['method'],'groq-generated-narrative');self.assertEqual(r['actions'][0]['text'],q)
        del payload['narrative']
        with patch('app.engine.groq_request',return_value=payload):self.assertEqual(analyze('Amina: '+q,'groq',True)['summary_views']['method'],'evidence-linked-template-synthesis')
    def test_max_lines(self):
        r=analyze('\n'.join(f'Omar: I will review ticket {i} by Friday.' for i in range(300)))
        self.assertEqual(len(r['actions']),300);self.assertIn('300 action candidates',str(r['summary_views']['executive']));self.assertEqual(len(r['summary_views']['detailed'][0]['source_ids']),300)
