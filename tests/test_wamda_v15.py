import unittest
from src.assistant import StudentAssistant
class WamdaV15(unittest.TestCase):
    def setUp(self): self.b=StudentAssistant()
    def test_all_new_patterns(self):
        for i in self.b.intents[102:119]:
            for lang in ('ar','en'):
                for q in i['patterns_'+lang]:
                    with self.subTest(q=q): self.assertEqual(self.b.respond(q)['intent_id'],i['intent_id'])
    def test_new_references(self):
        for i in self.b.intents[102:119]:
            self.assertEqual(i['evidence_status'],'community')
            self.assertTrue(any('t.me/BahaUniversity_Guide/' in r['url'] for r in self.b.by_intent(i['intent_id'])['references']))
    def test_iban_contact_and_portal(self):
        r=self.b.respond('الايبان غلط'); self.assertIn('rd@bu.edu.sa',r['answer']); self.assertEqual(r['links'][0]['id'],'banner')
    def test_newer_rules_preserved(self):
        self.assertIn('20',self.b.by_intent('credit_load')['answer']); self.assertIn('8',self.b.by_intent('withdraw_course')['answer']); self.assertEqual(self.b.by_intent('stipend_date')['evidence_status'],'estimate')
    def test_new_student_privacy(self):
        self.assertNotIn('آخر 6',self.b.by_intent('new_student_credentials')['answer']); self.assertIn('كلمة المرور',self.b.by_intent('new_student_credentials')['answer'])
