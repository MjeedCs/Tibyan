import unittest
from pathlib import Path
from src.assistant import StudentAssistant
from src.academic_tools import lecture_absence
import test_ui_flow

class AttendanceBudget(unittest.TestCase):
    def test_equal_remaining(self):
        r=lecture_absence([(30,2,4,0)])
        self.assertEqual(r['remaining'],[{'safe_unexcused':3,'safe_excused':10,'until_denial_unexcused':4,'until_denial_excused':11,'until_warning':2}])
    def test_shared_budget_with_excuses(self):
        r=lecture_absence([(30,2,4,2)])
        self.assertEqual(r['remaining'][0],{'safe_unexcused':3,'safe_excused':8,'until_denial_unexcused':4,'until_denial_excused':9,'until_warning':2})
        self.assertAlmostEqual(r['excused_pct'],100/15)
    def test_exact_boundary(self):
        self.assertEqual(lecture_absence([(20,2,4,1)])['remaining'][0],{'safe_unexcused':0,'safe_excused':4,'until_denial_unexcused':1,'until_denial_excused':5,'until_warning':0})
        self.assertEqual(lecture_absence([(20,2,5,1)])['remaining'][0]['until_denial_unexcused'],0)
    def test_mixed_duration(self):
        r=lecture_absence([(15,1,0,0),(15,3,4,0)])
        self.assertEqual([x['safe_unexcused'] for x in r['remaining']],[2,0])
        self.assertEqual([x['until_denial_unexcused'] for x in r['remaining']],[3,1])
    def test_slot_cannot_exceed_scheduled(self):
        r=lecture_absence([(1,1,0,0),(30,3,0,0)])
        self.assertEqual(r['remaining'][0]['safe_unexcused'],1)
        self.assertIsNone(r['remaining'][0]['until_denial_unexcused'])
        self.assertIsNone(r['remaining'][0]['until_warning'])

class ReadableStudentUI(unittest.TestCase):
    def test_no_old_year_in_all_student_answers(self):
        bot=StudentAssistant()
        h=test_ui_flow.UIFlowTests(); h.setUp()
        for i in bot.intents:
            for lang in ('ar','en'):
                r=bot.by_intent(i['intent_id'],lang)
                h.st.clear(); h.app['render_message']({'role':'assistant',**r})
                h.st.session_state.tibyan_messages=[{'role':'assistant',**r}]
                for output in (r['title'],r['answer'],'\n'.join(h.st.content),h.app['transcript']().decode('utf-8-sig')):
                    self.assertNotRegex(output,r'1444|١٤٤٤')
    def test_budget_display_no_formula_bilingual(self):
        h=test_ui_flow.UIFlowTests(); h.setUp(); h.st.click('open_tools')
        h.st.session_state.update(academic_tool='absence',absence_credits=4,absence_weekly=2,absence_weeks=15,absence_u_count=4,absence_e_count=0)
        for lang,labels in [('ar',['متبقي دون عذر قبل الحرمان: 3','متبقي بعذر قبل الحرمان: 10','إجمالي المحاضرات: 30']),('en',['Unexcused remaining before denial: 3','Excused remaining before denial: 10','Total scheduled lectures: 30'])]:
            h.st.session_state.tibyan_language=lang; h.render()
            for label in labels: self.assertIn(label,h.st.content)
            self.assertFalse(any('2 × 15' in c or 'Missed contact hours:' in c or 'ساعات الغياب:' in c for c in h.st.content))
    def test_type_styles(self):
        css=(Path(__file__).resolve().parents[1]/'assets'/'style.css').read_text()
        self.assertIn('html {font-size:18px}',css)
        self.assertIn('font-size:1.06rem',css)
        self.assertIn('font-size:1.05rem',css)
        self.assertIn('html{font-size:17px}',css)
