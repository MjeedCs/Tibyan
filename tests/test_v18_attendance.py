import unittest
from fractions import Fraction
from src.academic_tools import lecture_absence
import test_ui_flow

class LectureCalculationTests(unittest.TestCase):
    def test_two_and_four_credit_examples(self):
        two=lecture_absence([(15,2,4,0)])
        four=lecture_absence([(30,2,4,0)])
        self.assertAlmostEqual(two['absence_pct'],26.66666667)
        self.assertAlmostEqual(four['absence_pct'],13.33333333)
        self.assertEqual(two['status'],'denial')
        self.assertEqual(four['status'],'below_warning')
    def test_equal_count_different_duration(self):
        self.assertEqual(lecture_absence([(30,1,6,0)])['absence_pct'],lecture_absence([(30,2,6,0)])['absence_pct'])
    def test_mixed_duration(self):
        r=lecture_absence([(15,1,0,0),(15,3,5,0)])
        self.assertEqual(r['absence_pct'],25)
        self.assertEqual(r['status'],'denial')
        self.assertEqual(r['missed_hours'],15)
        self.assertEqual(r['planned'],30)
        self.assertEqual(r['missed'],5)
        self.assertEqual(r['attendance_pct'],75)
    def test_excused_and_boundaries(self):
        self.assertEqual(lecture_absence([(20,Fraction(4,3),4,0)])['status'],'warning')
        self.assertEqual(lecture_absence([(20,Fraction(4,3),5,0)])['status'],'denial')
        self.assertEqual(lecture_absence([(20,Fraction(4,3),6,0)])['status'],'denial')
        self.assertEqual(lecture_absence([(20,2,0,6)])['status'],'below_warning')
        self.assertEqual(lecture_absence([(20,2,0,5)])['status'],'below_warning')
    def test_invalid(self):
        for v in ([],[(0,1,0,0)],[(10,0,0,0)],[(10,2,8,3)],[(10,2,-1,0)],[(10,float('nan'),0,0)],[(10,2,1.2,0)]):
            with self.subTest(v=v),self.assertRaises(ValueError): lecture_absence(v)

class StudentUI18(unittest.TestCase):
    def setUp(self):
        self.h=test_ui_flow.UIFlowTests(); self.h.setUp(); self.st=self.h.st
    def test_all_answers_hide_reference_links(self):
        bot=self.h.app['assistant']
        from src.university_links import SERVICES
        allowed={v['url'] for v in SERVICES.values()}
        for lang in ('ar','en'):
            self.st.session_state.tibyan_language=lang
            for i in bot.intents:
                self.st.clear()
                # render_message from app uses the fake Streamlit module
                self.h.app['render_message']({'role':'assistant',**bot.by_intent(i['intent_id'],lang)})
                content='\n'.join(self.st.content)
                self.assertNotIn('المصدر والتفاصيل',content)
                self.assertNotIn('Source and details',content)
                self.assertNotIn('](',content)
                self.assertTrue(all(u in allowed for _,u in self.st.links))
                self.st.session_state.tibyan_messages=[{'role':'assistant',**bot.by_intent(i['intent_id'],lang)}]
                txt=self.h.app['transcript']().decode('utf-8-sig')
                self.assertNotIn('Evidence:',txt)
                self.assertNotIn('Reference:',txt)
                for ref in bot.by_intent(i['intent_id'],lang)['references']:
                    if ref.get('url') and ref['url'] not in allowed: self.assertNotIn(ref['url'],txt)
    def test_calculator_views(self):
        self.st.click('open_tools'); self.h.render()
        self.st.session_state.academic_tool='absence'; self.st.session_state.absence_credits=2
        self.st.session_state.absence_weekly=1; self.st.session_state.absence_u_count=4; self.h.render()
        self.assertIn('إجمالي الغياب: 26.67%',self.st.content)
        self.st.session_state.absence_credits=4; self.st.session_state.absence_weekly=2; self.h.render()
        self.assertIn('إجمالي الغياب: 13.33%',self.st.content)
        self.st.session_state.absence_mode='mixed'; self.st.session_state.absence_slot_duration_0_2=1.0
        self.st.session_state.absence_slot_duration_1_2=3.0; self.st.session_state.absence_slot_u_1=5; self.h.render()
        self.assertIn('إجمالي الغياب: 25.00%',self.st.content)
        self.st.session_state.tibyan_language='en'; self.h.render()
        self.assertIn('Total absence: 25.00%',self.st.content)
    def test_tools_no_reference_documents(self):
        self.st.click('open_tools')
        for choice in ('gpa','absence','calendar'):
            self.st.session_state.academic_tool=choice; self.h.render()
            self.assertFalse(any('](' in c for c in self.st.content))
