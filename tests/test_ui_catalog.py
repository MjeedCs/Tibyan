import unittest
from pathlib import Path
from src.assistant import StudentAssistant
from src.ui_catalog import QUICK_ACTIONS, TOPIC_META

class UICatalogTests(unittest.TestCase):
    def test_all_topics_have_cards(self):
        self.assertEqual(set(TOPIC_META), set(StudentAssistant().topics))

    def test_all_quick_actions_resolve_in_both_languages(self):
        assistant = StudentAssistant()
        ids = [item[0] for item in QUICK_ACTIONS]
        self.assertEqual(len(ids), len(set(ids)))
        for intent_id, ar, en in QUICK_ACTIONS:
            for lang, label in [('ar', ar), ('en', en)]:
                with self.subTest(intent=intent_id, language=lang):
                    self.assertTrue(label)
                    result = assistant.by_intent(intent_id, lang)
                    self.assertEqual(result['type'], 'answer')
                    self.assertEqual(result['intent_id'], intent_id)
                    self.assertTrue(result['answer'])

    def test_brand_assets_present(self):
        root = Path(__file__).resolve().parents[1]
        for file in ['assets/tibyan-mark.svg','assets/tibyan-mark.png','assets/style.css','.streamlit/config.toml']:
            self.assertTrue((root/file).is_file(), file)
