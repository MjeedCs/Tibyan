import unittest
from src.assistant import StudentAssistant
class DirectAnswerTests(unittest.TestCase):
    def setUp(self): self.bot=StudentAssistant()
    def test_finance_amounts(self):
        for lang in ('ar','en'):
            r=self.bot.by_intent('stipend_amount',lang)
            self.assertIn('990',r['answer']); self.assertIn('840',r['answer']); self.assertEqual(r['evidence_status'],'published')
            self.assertTrue(any('uqu.edu.sa' in ref['url'] for ref in r['references']))
    def test_honors_four(self):
        for lang in ('ar','en'):
            r=self.bot.by_intent('honors',lang)
            self.assertIn('3.75',r['answer']); self.assertIn('3.25',r['answer']); self.assertIn('60%',r['answer'])
    def test_training_policy(self):
        for lang in ('ar','en'):
            r=self.bot.by_intent('internship_requirements',lang)
            self.assertIn('10%',r['answer']); self.assertIn('20%',r['answer']); self.assertTrue(any('cua.gov.sa' in ref['url'] for ref in r['references']))
    def test_stipend_date_not_guaranteed(self):
        r=self.bot.by_intent('stipend_date'); self.assertIn('27',r['answer']); self.assertEqual(r['evidence_status'],'estimate')
