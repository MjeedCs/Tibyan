import unittest
from src.cleaner import preprocess_text
from src.matcher import TibyanMatcher


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.matcher = TibyanMatcher()

    def test_normalization(self):
        self.assertEqual(preprocess_text('إِضَافَة! FINAL'), 'اضافه final')

    def test_eight_topics(self):
        self.assertEqual(len(self.matcher.knowledge_base), 8)

    def test_short_unrelated_word(self):
        self.assertIsNone(self.matcher.match('a')['topic_id'])

    def test_empty(self):
        self.assertIsNone(self.matcher.match('')['topic_id'])

    def test_phrase(self):
        self.assertEqual(self.matcher.match('بلاك بورد')['topic_id'], 7)

    def test_language(self):
        self.assertEqual(self.matcher.match('BLACKBOARD!')['language'], 'en')
        self.assertEqual(self.matcher.match('كيف افتح Blackboard')['language'], 'ar')

    def test_tie(self):
        self.assertEqual(self.matcher.match('exam absence')['reason'], 'ambiguous')

    def test_baseline_diff(self):
        self.assertIsNone(self.matcher.baseline('BLACKBOARD!')['topic_id'])
        self.assertEqual(self.matcher.match('BLACKBOARD!')['topic_id'], 7)


if __name__ == '__main__':
    unittest.main()
