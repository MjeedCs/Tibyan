import unittest
from pathlib import Path
import test_ui_flow

class ResponsiveTests(unittest.TestCase):
    def setUp(self):
        self.h=test_ui_flow.UIFlowTests(); self.h.setUp()
    def test_home_form_and_one_shot_scroll(self):
        self.assertFalse(self.h.st.inputs)
        self.assertIn('home_form_submit',self.h.st.buttons)
        self.assertEqual(len(self.h.st.scripts),1)
        self.assertTrue(self.h.st.scripts[0][1]['unsafe_allow_javascript'])
        self.assertIn('scrollTop = 0',self.h.st.scripts[0][0])
        self.h.render(); self.assertFalse(self.h.st.scripts)
    def test_mobile_navigation_and_no_reset_on_tool_edit(self):
        for view in ('services','tools','home'):
            self.h.st.click('mobile_nav_'+view); self.h.render()
            self.assertEqual(self.h.st.session_state.tibyan_view,view)
            self.assertEqual(len(self.h.st.scripts),1)
            self.assertFalse(self.h.st.inputs)
            self.h.render(); self.assertFalse(self.h.st.scripts)
    def test_home_to_chat_preserves_history_and_normal_scroll(self):
        self.h.st.session_state.tibyan_home_question='كم مكافأة طالب علوم الحاسب؟'
        self.h.st.click('home_form_submit'); self.h.render()
        self.assertEqual(len(self.h.st.session_state.tibyan_messages),2)
        self.assertEqual(len(self.h.st.inputs),1)
        self.assertFalse(self.h.st.scripts)
        self.h.st.click('mobile_nav_home'); self.h.render()
        self.h.st.click('mobile_nav_chat'); self.h.render()
        self.assertEqual(len(self.h.st.session_state.tibyan_messages),2)
        self.assertFalse(self.h.st.scripts)
    def test_small_mark_and_mobile_css(self):
        root=Path(__file__).resolve().parents[1]
        self.assertLess((root/'assets/tibyan-mark.png').stat().st_size,60000)
        css=(root/'assets/style.css').read_text()
        self.assertIn('.st-key-mobile_nav',css)
        self.assertIn('flex:1 1 100%!important',css)
