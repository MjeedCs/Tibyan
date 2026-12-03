import unittest
from src.assistant import StudentAssistant

class AccuracyV16(unittest.TestCase):
    def setUp(self): self.b=StudentAssistant()
    def test_cs_stipend(self):
        for q in ('كم يعطون طالب علوم الحاسب كل شهر؟','كم يعطونا كل شهر طالب الحاسب','كم مكافاة طلاب الحاسب','how much is the computer science stipend'):
            with self.subTest(q=q):
                a=self.b.respond(q);self.assertEqual(a['intent_id'],'stipend_cs');self.assertIn('990',a['answer'])
    def test_banner_recovery(self):
        for q in ('نسيت باسورد بنر','نسيت الباسورد حق بنر','استعادة كلمة مرور بنر','forgot my banner password'):
            with self.subTest(q=q):
                a=self.b.respond(q);self.assertEqual(a['intent_id'],'banner_password');self.assertEqual(a['links'][0]['id'],'banner')
                self.assertTrue('السجل المدني' in a['answer'] or 'civil registry' in a['answer'])
    def test_target_direction(self):
        for q,k in [('أبي أحول من حاسب لهندسة وش المعدل المطلوب؟','transfer_engineering'),('معدلي 2.9 أقدر أحول حاسب من كلية العلوم؟','transfer_cs'),('معدلي 2.7 اقدر احول للحاسب من العلوم','transfer_cs'),('My GPA is 2.9 can I transfer to computer science from science?','transfer_cs')]:
            with self.subTest(q=q): self.assertEqual(self.b.respond(q)['intent_id'],k)
    def test_gpa_threshold(self):
        for score,word in [('2.7','لا يحقق'),('2.8','يحقق'),('2.9','يحقق')]:
            a=self.b.respond(f'معدلي {score} اقدر احول للحاسب من العلوم')['answer']
            self.assertIn(word,a);self.assertIn('2.8',a)
            if score!='2.7':self.assertNotIn('لا يحقق',a)
        self.assertNotIn('فمعدلك',self.b.respond('معدلي 3.5 من 5 اقدر احول للحاسب من العلوم')['answer'])
    def test_denial_and_outside(self):
        self.assertEqual(self.b.respond('كم غياب ويجيني DN؟')['intent_id'],'denial')
        self.assertEqual(self.b.respond('كيف اطبخ الرز')['type'],'fallback')
    def test_historical_not_current(self):
        a=self.b.respond('تحويل طب')
        self.assertEqual(a['intent_id'],'transfer_health_archive');self.assertIn('1447',a['answer']);self.assertIn('لا يمكن',a['answer'])
        self.assertIn('داخل الكلية 2.5',self.b.by_intent('transfer_engineering')['answer'])
