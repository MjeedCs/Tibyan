"""Regression checks for the transcribed 1448 AH documents; not independent accuracy evaluation."""
import unittest
from datetime import date
from src.academic_tools import CALENDAR_EVENTS, calendar_status
from src.assistant import StudentAssistant
class DocumentTests(unittest.TestCase):
    def setUp(self): self.bot=StudentAssistant()
    def test_calendar_dates_and_pages(self):
        e={x['id']:x for x in CALENDAR_EVENTS}
        self.assertEqual(len(e),31)
        for key,start,end,page in [('withdraw1','2026-12-05','2026-12-05',1),('early2','2026-12-20','2027-01-07',1),('final1','2026-12-27','2027-01-07',1),('transfer2','2027-01-11','2027-01-13',1),('term2_start','2027-01-17','2027-01-17',2),('final2','2027-06-06','2027-06-22',2),('transfer_next','2027-07-05','2027-07-12',2)]:
            self.assertEqual((e[key]['start'],e[key]['end'],e[key]['page']),(start,end,page))
    def test_calendar_status_boundaries(self):
        s,e='2027-01-11','2027-01-13'
        for d,status in [(date(2027,1,10),'upcoming'),(date(2027,1,11),'active'),(date(2027,1,13),'active'),(date(2027,1,14),'past')]: self.assertEqual(calendar_status(s,e,d),status)
    def test_transfer_thresholds(self):
        for k,thresholds in [('transfer_cs',['2.5','2.8','3.5','3.0']),('transfer_engineering',['2.5','3.5']),('transfer_science',['1.75','2.75']),('transfer_business',['3.5']),('transfer_education',['2.7','1.5','2.5'])]:
            for lang in ('ar','en'):
                r=self.bot.by_intent(k,lang)
                self.assertEqual(r['evidence_status'],'published')
                for threshold in thresholds: self.assertIn(threshold,r['answer'])
                self.assertIn('July 2026' if lang=='en' else 'يوليو 2026',r['answer'])
    def test_actual_queries(self):
        for q,k in [('كم معدل التحويل الى كلية الحاسبات','transfer_cs'),('كم لازم معدلي عشان احول للحاسب','transfer_cs'),('متى يفتح التحويل الداخلي','transfer_dates'),('متى تبدا اجازة عيد الفطر','fitr_break'),('transfer to computer science','transfer_cs'),('when is external transfer','transfer_dates'),('متى يبدا الفصل الثاني','next_term'),('متى الفاينل','exam_schedule')]:
            with self.subTest(q=q): self.assertEqual(self.bot.respond(q)['intent_id'],k)
    def test_source_versions(self):
        for k in ('calendar','next_term','exam_schedule','registration_date','withdraw_deadline','finals_second','transfer_dates'):
            r=self.bot.by_intent(k,'en'); self.assertEqual(r['evidence_status'],'published'); self.assertIn('PDF p.',r['reference_detail']);self.assertIn('university PDF',r['references'][0]['en'])
        for k in ('internal_transfer','external_transfer','transfer_general'):
            r=self.bot.by_intent(k,'en');self.assertIn('24',r['answer']);self.assertIn('2026',r['answer']);self.assertIn('PDF p.',r['reference_detail'])
    def test_stipend_remains_estimate(self):
        self.assertEqual(self.bot.by_intent('stipend_date')['evidence_status'],'estimate')
