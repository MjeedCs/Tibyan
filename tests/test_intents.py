import unittest
from src.assistant import StudentAssistant

class IntentTests(unittest.TestCase):
    def setUp(self):
        self.bot=StudentAssistant()
    def test_all_intents_have_bilingual_content(self):
        self.assertEqual(len(self.bot.intents),122)
        self.assertEqual(len({i['intent_id'] for i in self.bot.intents}),122)
        for i in self.bot.intents:
            for lang in ('ar','en'):
                self.assertTrue(i['answer_'+lang])
                self.assertTrue(i['patterns_'+lang])
                self.assertEqual(self.bot.by_intent(i['intent_id'],lang)['topic_id'],i['topic_id'])
    def test_examples(self):
        cases=[('كيف اسجل مادة','register'),('كيف احذف مادة','drop'),('وين جدولي','schedule'),('ابي تأجيل فصل','postpone'),('متى يفتح التسجيل','registration_date'),('وين درجاتي','grades'),('جدول الاختبارات النهائي','exam_schedule'),('درجتي غلط','appeal'),('احسب معدلي','gpa'),('كيف اشوف غيابي','attendance'),('هل اقدر اقدم عذر طبي','excuse'),('انا محروم من الاختبار','denial'),('فاتني الاختبار','missed_exam'),('ماهو التدريب التعاوني','internship_definition'),('وين أسجل في التدريب التعاوني','internship_apply'),('كم ساعة تدريب','internship_requirements'),('كيف اختار فكرة مشروع التخرج','graduation_project'),('مين مرشدي','advisor'),('الخطة الدراسية','study_plan'),('عندي إنذار أكاديمي','warning'),('اي مواد اسجل','course_choice'),('المكافأة متى تنزل','stipend_date'),('ليش تأخرت المكافأة','stipend_missing'),('متى تتوقف المكافأة','stipend_eligibility'),('كيف اغير الايبان','iban'),('كم المكافأة','stipend_amount'),('رافد ما يفتح','login'),('كيف ارفع الواجب','assignment'),('كيف ادخل محاضرة افتراضية','virtual_class'),('المقرر ما يظهر في رافد','missing_course'),('كيف اطلع السجل الاكاديمي','transcript'),('ابي تعريف طالب','enrollment_letter'),('وين وثيقة التخرج','certificate'),('ابغى سجل بالانجليزي','document_language'),('What is an internship?','internship_definition'),('Where is the exam schedule?','exam_schedule'),('When is the stipend paid?','stipend_date'),('I cannot access Blackboard','login'),('How can I request an English transcript?','document_language'),('How do I apply for an internship?','internship_apply')]
        for q,expected in cases:
            with self.subTest(q=q): self.assertEqual(self.bot.respond(q)['intent_id'],expected)
    def test_context(self):
        self.assertEqual(self.bot.respond('متى تنزل',6)['intent_id'],'stipend_date')
        self.assertEqual(self.bot.respond('ما نزلت',6)['intent_id'],'stipend_missing')
        self.assertEqual(self.bot.respond('ما يفتح',7)['intent_id'],'login')
        self.assertEqual(self.bot.respond('كيف اطبخ الرز',6)['type'],'fallback')
        self.assertEqual(self.bot.respond('ما نزلت')['type'],'fallback')
    def test_clarification(self):
        r=self.bot.respond('المكافأة')
        self.assertEqual(r['type'],'clarify')
        self.assertEqual(len(r['suggestions']),sum(i['topic_id']==6 for i in self.bot.intents))
        self.assertEqual(self.bot.respond('رافد')['type'],'clarify')
    def test_outside(self):
        for q in ('What is the weather tomorrow?','كيف اصلح سيارتي','كم سعر الايفون',''):
            self.assertEqual(self.bot.respond(q)['type'],'fallback')
