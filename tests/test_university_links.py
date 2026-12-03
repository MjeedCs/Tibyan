import unittest
from src.assistant import StudentAssistant
from src.university_links import SERVICES

class ServiceLinksTests(unittest.TestCase):
    def setUp(self):
        self.bot = StudentAssistant()

    def test_all_intents_have_valid_service_links(self):
        for i in self.bot.intents:
            for lang in ('ar','en'):
                with self.subTest(intent=i['intent_id'], lang=lang):
                    r = self.bot.by_intent(i['intent_id'], lang)
                    self.assertEqual(r['source'], r['links'][0]['url'])
                    self.assertEqual(r['source'], i['source'])
                    self.assertIn('university', [link['id'] for link in r['links']])
                    self.assertEqual(len(r['links']), len({x['id'] for x in r['links']}))
                    for x in r['links']:
                        self.assertEqual(x['url'], SERVICES[x['id']]['url'])

    def test_relevant_primary_destinations(self):
        for intent, key in [('register','banner'),('grades','banner'),('iban','banner'),('transcript','banner'),('assignment','blackboard'),('login','blackboard'),('internship_apply','university'),('stipend_date','university')]:
            with self.subTest(intent=intent):
                self.assertEqual(self.bot.by_intent(intent)['links'][0]['id'], key)

    def test_missing_course_links_both_systems(self):
        r = self.bot.respond('المقرر ما يظهر في رافد')
        self.assertEqual([link['id'] for link in r['links']], ['blackboard','banner','university'])

    def test_explicit_navigation_bilingual(self):
        for q, key in [('رابط البلاك بورد','blackboard'),('رابط بنر','banner'),('رابط الجامعة','university'),('Blackboard link','blackboard'),('Banner URL','banner'),('university website','university')]:
            with self.subTest(q=q):
                self.assertEqual(self.bot.respond(q)['source'], SERVICES[key]['url'])

    def test_no_link_for_unrelated_questions(self):
        self.assertFalse(self.bot.respond('كيف اطبخ الرز').get('links'))
