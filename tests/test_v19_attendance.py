import unittest
from unittest.mock import patch
import test_ui_flow

class AutomaticLectureTotals(unittest.TestCase):
    def setUp(self):
        self.h=test_ui_flow.UIFlowTests(); self.h.setUp(); self.st=self.h.st
        self.st.click('open_tools'); self.h.render()
        self.st.session_state.update(academic_tool='absence',absence_credits=4,absence_weekly=2,absence_weeks=19,absence_u_count=9)

    def test_equal_total_automatic_both_languages(self):
        self.st.session_state.absence_planned_2_19=100  # obsolete value ignored
        for lang,expected in [('ar','إجمالي الغياب: 23.68%'),('en','Total absence: 23.68%')]:
            self.st.session_state.tibyan_language=lang
            with patch.object(self.st,'number_input',wraps=self.st.number_input) as inputs:
                self.h.render()
                self.assertFalse(any(c.kwargs['key'].startswith('absence_planned_') for c in inputs.call_args_list))
            self.assertIn(expected,self.st.content)
            self.assertIn(('إجمالي المحاضرات: 38' if lang=='ar' else 'Total scheduled lectures: 38'),self.st.content)
        self.st.session_state.absence_weeks=15; self.h.render()
        self.assertIn('Total absence: 30.00%',self.st.content)

    def test_mixed_total_automatic(self):
        self.st.session_state.update(absence_mode='mixed',absence_slot_duration_0_2=1.0,absence_slot_duration_1_2=3.0,absence_slot_u_1=5,absence_slot_count_1_19=100)
        with patch.object(self.st,'number_input',wraps=self.st.number_input) as inputs:
            self.h.render()
            self.assertFalse(any(c.kwargs['key'].startswith('absence_slot_count_') for c in inputs.call_args_list))
        self.assertIn('إجمالي الغياب: 19.74%',self.st.content)
        self.assertIn('إجمالي المحاضرات: 38',self.st.content)
