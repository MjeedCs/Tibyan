import unittest
from datetime import date,timedelta
from src.academic_tools import lecture_absence, absence, DEFAULT_TEACHING_WEEKS
from src.assistant import StudentAssistant

class PolicyV21(unittest.TestCase):
    def test_inclusive_boundaries(self):
        for u,e,expected in [(3,0,'below_warning'),(4,0,'warning'),(5,0,'denial'),(0,9,'below_warning'),(0,10,'denial'),(3,7,'denial'),(4,5,'warning'),(4,6,'denial')]:
            with self.subTest(u=u,e=e):
                self.assertEqual(lecture_absence([(20,2,u,e)])['status'],expected)
                self.assertEqual(absence(40,2*u,2*e)[2],expected)
    def test_exhaustive_equal_length_counts(self):
        # Independent brute-force oracle: enumerate every possible extra absence.
        for n in range(1,41):
            for u in range(n+1):
                for e in range(n-u+1):
                    def denied(a,b): return 4*a>=n or 2*(a+b)>=n
                    r=lecture_absence([(n,1,u,e)])
                    self.assertEqual(r['status']=='denial',denied(u,e))
                    for field,du,de in [('unexcused',1,0),('excused',0,1)]:
                        safe=[k for k in range(n-u-e+1) if not denied(u+k*du,e+k*de)]
                        reached=[k for k in range(n-u-e+1) if denied(u+k*du,e+k*de)]
                        self.assertEqual(r['remaining'][0]['safe_'+field],max(safe,default=0))
                        self.assertEqual(r['remaining'][0]['until_denial_'+field],min(reached,default=None))
    def test_total_limit_constrains_unexcused(self):
        r=lecture_absence([(40,2,2,17)])['remaining'][0]
        self.assertEqual((r['safe_unexcused'],r['safe_excused'],r['until_denial_unexcused'],r['until_denial_excused']),(0,0,1,1))
    def test_mixed_weighted_boundaries(self):
        self.assertEqual(lecture_absence([(10,1,0,0),(10,3,0,7)])['status'],'denial')
        self.assertEqual(lecture_absence([(10,1,0,0),(10,3,3,0)])['status'],'warning')
        self.assertEqual(lecture_absence([(10,1,0,0),(10,3,4,0)])['status'],'denial')
    def test_calendar_default_and_days(self):
        def weekdays(start,end,holidays):
            d=date.fromisoformat(start); end=date.fromisoformat(end); count=0
            while d<end:
                if d.weekday() in (6,0,1,2,3) and not any(a<=d.isoformat()<=b for a,b in holidays): count+=1
                d+=timedelta(days=1)
            return count
        self.assertEqual(weekdays('2026-08-23','2026-12-27',[('2026-09-23','2026-09-24'),('2026-11-20','2026-11-28')]),83)
        self.assertEqual(weekdays('2027-01-17','2027-06-06',[('2027-02-19','2027-03-13'),('2027-05-07','2027-05-22')]),75)
        self.assertEqual(DEFAULT_TEACHING_WEEKS,15)
    def test_chat_matches_policy(self):
        bot=StudentAssistant()
        for q in ['كم نسبة الغياب بعذر','كم غياب بعذر وانحرم','كم الغياب بدون عذر','what is the excused absence limit','كم غياب وانحرم']:
            with self.subTest(q=q):
                r=bot.respond(q); self.assertEqual(r['intent_id'],'denial'); self.assertIn('50%',r['answer']); self.assertIn('25%',r['answer'])
