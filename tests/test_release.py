"""Development regression checks, not independent NLP evaluation."""
import unittest
import json
from pathlib import Path
from urllib.parse import urlparse
from src.assistant import StudentAssistant
from src.university_links import SERVICES

class ReleaseTests(unittest.TestCase):
    def setUp(self): self.bot = StudentAssistant()
    def test_polite_portal_requests(self):
        for q,k in [('رابط جامعتي','banner'),('myBU link','banner'),('كيف ادخل بنر','banner'),('رابط البلاك بورد لو سمحت','blackboard'),('ابي رابط البانر','banner'),('please university link','university'),('كيف ادخل البلاك بورد','blackboard')]:
            with self.subTest(q=q): self.assertEqual(self.bot.respond(q)['source'],SERVICES[k]['url'])
    def test_no_redirect_for_login_problem(self):
        self.assertEqual(self.bot.respond('رافد ما يفتح')['intent_id'],'login')
    def test_https_official_destinations(self):
        for url in [x['url'] for x in SERVICES.values()]:
            with self.subTest(url=url):
                p=urlparse(url)
                self.assertEqual(p.scheme,'https')
                self.assertTrue(p.hostname=='bu.edu.sa' or p.hostname.endswith('.bu.edu.sa'))
    def test_all_answer_shapes(self):
        for i in self.bot.intents:
            for lang in ('ar','en'):
                with self.subTest(intent=i['intent_id'],lang=lang):
                    r=self.bot.by_intent(i['intent_id'],lang)
                    self.assertEqual(r['type'],'answer')
                    self.assertEqual(r['title'],i['title_'+lang])
                    self.assertTrue(r['answer'].strip())
                    self.assertTrue(r['links'])
    def test_noise_and_long_query(self):
        for q in (' ', '!!!', '12345', '😂', 'xyz '*250, '<script>alert(1)</script>'):
            with self.subTest(q=q): self.assertEqual(self.bot.respond(q)['type'],'fallback')
    def test_frozen_evaluation_unchanged_shape(self):
        root=Path(__file__).resolve().parents[1]
        self.assertEqual(len(json.loads((root/'data/test_set.json').read_text())),20)
        self.assertEqual(len(json.loads((root/'data/diagnostic_set.json').read_text())),47)
