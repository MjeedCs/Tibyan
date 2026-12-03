import unittest
from datetime import date
from collections import Counter
from src.assistant import StudentAssistant
from src.academic_tools import term_gpa,cumulative_gpa,absence,indicative_stipend,CALENDAR
class AcademicTests(unittest.TestCase):
    def test_term_scale(self):
        self.assertAlmostEqual(term_gpa([(3,'A'),(2,'B')]),4.45)
        self.assertAlmostEqual(term_gpa([(3,'A'),(2,'B')],4),3.45)
        self.assertEqual(term_gpa([(3,'F')]),1)
        self.assertEqual(term_gpa([(3,'DN')],4),0)
    def test_cumulative(self):
        self.assertAlmostEqual(cumulative_gpa(45,4,15,4.5),4.125)
        self.assertEqual(cumulative_gpa(0,0,3,5),5)
    def test_invalid(self):
        for call in (lambda:term_gpa([]),lambda:term_gpa([(0,'A')]),lambda:term_gpa([(3,'W')]),lambda:cumulative_gpa(4,6,3,4),lambda:absence(0,0),lambda:absence(40,30,11),lambda:absence(40,-1)):
            with self.assertRaises(ValueError): call()
    def test_absence_boundaries(self):
        self.assertEqual(absence(40,7)[2],'below_warning')
        self.assertEqual(absence(40,8)[2],'warning')
        self.assertEqual(absence(40,10)[2],'denial')
        self.assertEqual(absence(40,11)[2],'denial')
        self.assertEqual(absence(40,0,11)[2],'below_warning')
    def test_stipend_rollover(self):
        self.assertEqual(indicative_stipend(date(2026,12,3)),(date(2026,12,27),24))
        self.assertEqual(indicative_stipend(date(2026,12,27)),(date(2026,12,27),0))
        self.assertEqual(indicative_stipend(date(2026,12,28)),(date(2027,1,27),30))
    def test_calendar(self):
        for _,_,s,e in CALENDAR: self.assertLessEqual(date.fromisoformat(s),date.fromisoformat(e))
    def test_evidence_metadata(self):
        b=StudentAssistant(); self.assertEqual(len(b.intents),122)
        for i in b.intents:
            self.assertIn(i['evidence_status'],{'published','estimate','guidance','community'})
            if i['evidence_status']!='guidance': self.assertTrue(i['reference_ids'])
            for lang in ('ar','en'):
                r=b.by_intent(i['intent_id'],lang); self.assertEqual(r['reviewed_on'],'2026-12-03'); self.assertEqual(len(r['references']),len(i['reference_ids']))
    def test_new_intent_examples(self):
        b=StudentAssistant()
        for i in b.intents[34:]:
            for lang in ('ar','en'):
                with self.subTest(i=i['intent_id'],lang=lang): self.assertEqual(b.respond(i['patterns_'+lang][0])['intent_id'],i['intent_id'])
    def test_estimates_not_official(self):
        b=StudentAssistant()
        for k in ('stipend_date','stipend_weekend'):
            self.assertEqual(b.by_intent(k)['evidence_status'],'estimate')
