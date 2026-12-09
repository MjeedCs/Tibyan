"""Regression checks for the public interface; no live Streamlit/browser claimed."""
import unittest
import test_ui_flow
from src.university_links import SERVICES

class StabilityTests(unittest.TestCase):
    def setUp(self):
        self.h=test_ui_flow.UIFlowTests(); self.h.setUp()
    def test_repeated_portals_in_long_conversation(self):
        for _ in range(12):
            self.h.app['ask_question']('رابط بنر'); self.h.render()
        self.assertEqual(len(self.h.st.session_state.tibyan_messages),24)
        self.assertEqual(set(u for _,u in self.h.st.links),{s['url'] for s in SERVICES.values()})
        self.assertGreater(sum(u==SERVICES['banner']['url'] for _,u in self.h.st.links),10)
    def test_submit_once_no_manual_rerun(self):
        self.h.st.session_state['tibyan_home_question']='كم مكافأة طالب علوم الحاسب؟'
        self.h.st.click('home_form_submit'); self.h.render()
        self.assertEqual(len(self.h.st.session_state.tibyan_messages),2)
        self.h.st.session_state['tibyan_chat_input']='رابط بنر'
        self.h.st.inputs[0]['on_submit'](); self.h.render()
        self.assertEqual(len(self.h.st.session_state.tibyan_messages),4)
        self.h.render(); self.assertEqual(len(self.h.st.session_state.tibyan_messages),4)
        self.assertEqual(self.h.st.session_state.tibyan_view,'chat')
    def test_separate_sessions(self):
        other=test_ui_flow.UIFlowTests(); other.setUp()
        self.h.app['ask_question']('رابط بنر'); self.h.render()
        self.assertFalse(other.st.session_state.tibyan_messages)
    def test_no_version_badge_and_mobile_sidebar(self):
        self.assertNotIn('V22','\n'.join(self.h.st.content))
        self.assertEqual(self.h.st.config['initial_sidebar_state'],'auto')
    def test_links_allowlist(self):
        self.h.st.clear()
        self.h.app['service_buttons']([{'url':'javascript:alert(1)','ar':'x','en':'x'},SERVICES['banner'],SERVICES['banner']], 'en')
        self.assertEqual([u for _,u in self.h.st.links],[SERVICES['banner']['url']])
