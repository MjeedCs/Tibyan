import unittest
from src.assistant import StudentAssistant

class ReliabilityV17(unittest.TestCase):
    def setUp(self): self.b=StudentAssistant()
    def test_previous_failures(self):
        for q,k in [('كم معدل الإنذار الأكاديمي؟','warning'),('كم ساعة أقدر أنزل؟','credit_load'),('كيف أطلع سجلي الأكاديمي؟','transcript'),('كيف أحول طب؟','transfer_health_archive'),('كم المعدل المطلوب للتحويل من علوم الحاسب إلى الهندسة؟','transfer_engineering'),('كم مكافأة تخصص إدارة أعمال؟','stipend_amount'),('كم مكافأة التفوق ومتى تنزل؟','excellence_stipend')]:
            with self.subTest(q=q): self.assertEqual(self.b.respond(q)['intent_id'],k)
    def test_uncertain_questions(self):
        for q,k in [('اذا وافق يوم 27 الجمعة متى تنزل المكافأة؟','stipend_weekend'),('متى تنقطع المكافاة','stipend_eligibility'),('متى ترجع المكافأة بعد ما يرتفع معدلي؟','stipend_eligibility'),('شروط مكافاة التفوق','excellence_stipend'),('كم ساعة تدريب علوم الحاسب','training_cs'),('كم ساعة لازم اجتاز قبل التدريب','internship_requirements'),('كيف اقدم عذر طبي','excuse'),('كيف اطلع تعريف طالب','enrollment_letter'),('كيف استخرج السجل الاكاديمي الرسمي','transcript'),('كيف استخرج وثيقة التخرج','certificate'),('هل التحويل للتخصصات الصحية متاح','transfer_health_archive'),('كم ساعة تبقى بعد الاعتذار عن مقرر','withdraw_course')]:
            with self.subTest(q=q): self.assertEqual(self.b.respond(q)['intent_id'],k)
    def test_english(self):
        for q,k in [('what gpa triggers academic warning','warning'),('when does stipend resume','stipend_eligibility'),('stipend falls on friday','stipend_weekend'),('how much and when is excellence stipend paid','excellence_stipend'),('computer science internship hours','training_cs'),('credits required before internship','internship_requirements'),('how do i get my academic transcript','transcript'),('can i transfer to medicine','transfer_health_archive')]:
            with self.subTest(q=q): self.assertEqual(self.b.respond(q)['intent_id'],k)
    def test_no_false_certainty(self):
        for lang in ('ar','en'):
            self.assertIn('1.00',self.b.by_intent('warning',lang)['answer'])
            self.assertIn('1.00',self.b.by_intent('stipend_eligibility',lang)['answer'])
            self.assertIn('3.50',self.b.by_intent('excellence_stipend',lang)['answer'])
            self.assertIn('1447',self.b.by_intent('transfer_health_archive',lang)['answer'])
            self.assertIn('2026',self.b.by_intent('withdraw_course',lang)['answer'])
            self.assertEqual(self.b.by_intent('stipend_weekend',lang)['evidence_status'],'estimate')
        self.assertIn('تحدد فئة البرنامج',self.b.respond('كم مكافأة تخصص إدارة أعمال؟')['answer'])
    def test_existing_routes_and_out_of_scope(self):
        self.assertEqual(self.b.respond('كم يعطون طالب علوم الحاسب كل شهر؟')['intent_id'],'stipend_cs')
        self.assertEqual(self.b.respond('نسيت باسورد بنر')['intent_id'],'banner_password')
        for q in ('كيف اطبخ الرز','who won the world cup','ما عاصمة اليابان'):
            self.assertEqual(self.b.respond(q)['type'],'fallback')
