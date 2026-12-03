import unittest
from src.academic_tools import scheduled_lecture_absence
import test_ui_flow

class ActualScheduleTests(unittest.TestCase):
    def test_user_example(self):
        r,_=scheduled_lecture_absence(16,[(1,3,0,0,0)])
        self.assertEqual((r['total_hours'],r['planned']),(48,16))
        self.assertEqual(r['remaining'][0],dict(safe_unexcused=3,safe_excused=7,until_denial_unexcused=4,until_denial_excused=8,until_warning=4))
        r,_=scheduled_lecture_absence(16,[(1,3,0,4,0)])
        self.assertEqual((r['unexcused_pct'],r['status']),(25,'denial'))
    def test_canceled_unreplaced(self):
        r,_=scheduled_lecture_absence(16,[(1,3,2,3,0)])
        self.assertEqual((r['planned'],r['total_hours'],r['excluded']),(14,42,2))
        self.assertEqual(r['status'],'warning')
        self.assertEqual(r['remaining'][0]['until_denial_unexcused'],1)
    def test_mixed_and_cancellation(self):
        r,g=scheduled_lecture_absence(16,[(1,1,1,1,0),(1,3,2,2,1)])
        self.assertEqual((r['total_hours'],r['planned'],r['missed_hours']),(57,29,10))
        self.assertAlmostEqual(r['unexcused_pct'],700/57)
        self.assertEqual([v[0] for v in g],[15,14])
    def test_combined_limit(self):
        r,_=scheduled_lecture_absence(16,[(1,3,0,2,5)])
        self.assertEqual(r['remaining'][0]['until_denial_excused'],1)
        self.assertEqual(r['remaining'][0]['until_denial_unexcused'],1)
        self.assertEqual(r['remaining'][0]['safe_excused'],0)
    def test_invalid(self):
        for weeks,slots in [(0,[(1,3,0,0,0)]),(16,[(1,3,17,0,0)]),(16,[(1,3,16,0,0)]),(16,[(1,3,2,15,0)]),(16,[(1,3,-1,0,0)])]:
            with self.subTest(weeks=weeks,slots=slots),self.assertRaises(ValueError): scheduled_lecture_absence(weeks,slots)
    def test_ui_example_bilingual(self):
        h=test_ui_flow.UIFlowTests(); h.setUp(); h.st.click('open_tools')
        h.st.session_state.update(academic_tool='absence',absence_weeks=16,absence_weekly=1,absence_duration=3.0)
        for lang,lines in [('ar',['إجمالي المحاضرات: 16','إجمالي ساعات الدوام للمقرر: 48 ساعة','متبقي دون عذر قبل الحرمان: 3','متبقي بعذر قبل الحرمان: 7']),('en',['Total scheduled lectures: 16','Total course contact hours: 48 hours','Unexcused remaining before denial: 3','Excused remaining before denial: 7'])]:
            h.st.session_state.tibyan_language=lang; h.render()
            for line in lines: self.assertIn(line,h.st.content)
        h.st.session_state.update(absence_excluded=2,absence_u_count=4); h.render()
        self.assertIn('Total scheduled lectures: 14',h.st.content)
        self.assertIn('Unexcused absence: 28.57%',h.st.content)
