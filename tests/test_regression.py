import json,unittest
from pathlib import Path
from app.engine import parse_transcript,predictions,attribution,analyze,validate_llm
CASES=json.loads((Path(__file__).resolve().parents[1]/'examples/regression-cases.json').read_text())
class RegressionTests(unittest.TestCase):
    def test_known_edge_cases(self):
        for case in CASES:
            with self.subTest(case=case['transcript']):
                t=parse_transcript(case['transcript'])[0]
                self.assertEqual(predictions([t])[0][0],case['expected'])
                if case['expected']=='action': self.assertEqual(attribution(t),(case['owner'],case['deadline']))
    def test_remote_rejects_conditional_and_negated(self):
        t=parse_transcript('Omar: I will not submit the document.\nOmar: If approved, I will send it.\nOmar: I will send notes by Friday.')
        rows=[{'source_id':x.id,'quote':x.text,'text':x.text} for x in t]
        r=validate_llm({'summary':[rows[2]],'actions':rows,'decisions':[],'risks':[],'questions':[]},t)
        self.assertEqual(len(r['actions']),1)
        self.assertEqual(r['discarded_entries'],2)
    def test_rule_scores_not_misrepresented(self):
        r=analyze('Omar: I will send notes by Friday.')['actions'][0]
        self.assertEqual(r['classification_method'],'rule')
        self.assertNotIn('model_score',r)
    def test_explicit_negative_decision(self):
        self.assertEqual(len(analyze('Omar: We agreed not to send credentials.')['decisions']),1)
    def test_new_date_formats(self):
        for phrase in ['January 4, 2027','15 January 2027','2027-01-05','5 PM','next Tuesday','Friday at 17:30']:
            with self.subTest(phrase=phrase):
                r=analyze('Omar: I will send notes by '+phrase+'.')['actions'][0]
                self.assertEqual(r['deadline'],phrase)

    def test_separate_integration_sample(self):
        sample=(Path(__file__).resolve().parents[1]/'examples/client-integration-meeting.txt').read_text()
        r=analyze(sample)
        self.assertEqual([len(r[k]) for k in ('actions','decisions','risks','questions')],[7,4,5,0])
        self.assertEqual([x['source_id'] for x in r['actions']],['L003','L006','L008','L012','L015','L017','L020'])
        self.assertEqual([x['source_id'] for x in r['risks']],['L004','L009','L011','L016','L018'])
        self.assertEqual([x['source_id'] for x in r['decisions']],['L005','L010','L014','L019'])
