import unittest
from datetime import date
from src.assistant import StudentAssistant
from src.academic_tools import CALENDAR
from src.university_links import SERVICES

class WamdaTests(unittest.TestCase):
    def setUp(self): self.bot=StudentAssistant()
    def test_new_intents_bilingual(self):
        cases=[('كيف اسجل بال crn','crn_registration'),('transfer results','transfer_result'),('كيف افعل البريد الجامعي','student_email'),('masters course registration','postgrad_registration'),('اختبار تحديد مستوى الانجليزي','english_placement'),('when is excellence stipend paid','excellence_stipend')]
        for q,k in cases:
            with self.subTest(q=q):
                r=self.bot.respond(q); self.assertEqual(r['intent_id'],k); self.assertEqual(r['evidence_status'],'published' if k=='excellence_stipend' else 'community'); self.assertTrue(any(x['url'].startswith('https://t.me/BahaUniversity_Guide/') for x in r['references']))
    def test_historical_dates_not_upcoming(self):
        for lang in ('ar','en'):
            self.assertIn('انتهت' if lang=='ar' else 'closed',self.bot.by_intent('postgrad_registration',lang)['answer'])
            self.assertIn('انتهت' if lang=='ar' else 'ended',self.bot.by_intent('registration_date',lang)['answer'])
        entry=CALENDAR[0]; self.assertLess(date.fromisoformat(entry[3]),date(2026,12,3))
    def test_calendar_attachment_now_verified(self):
        r=self.bot.by_intent('calendar','en'); self.assertEqual(r['evidence_status'],'published'); self.assertIn('17 January 2027',r['answer']); self.assertTrue(any(x['url'].endswith('/1397') for x in r['references']))
    def test_primary_portals_unchanged(self):
        self.assertEqual(set(SERVICES),{'banner','blackboard','university'})
        for i in self.bot.intents:
            r=self.bot.by_intent(i['intent_id']); self.assertTrue(all(x['url'] in {s['url'] for s in SERVICES.values()} for x in r['links']))
