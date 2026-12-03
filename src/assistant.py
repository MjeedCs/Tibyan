"""Second-stage, deterministic intent selection for the interactive assistant.
The original topic matcher is retained for the frozen v1 experiment.
"""
import json
import re
from pathlib import Path
from src.cleaner import preprocess_text
from src.academic_tools import indicative_stipend
from src.university_links import links_for, navigation_answer
from src.matcher import TibyanMatcher, contains_phrase, detect_language, FALLBACK

ROOT = Path(__file__).resolve().parents[1]
# These short patterns need an explicit topic or a recent topic context.
CONTEXT_ONLY = {preprocess_text(x) for x in ('تأخرت','ما نزلت','مانزلت','لم تنزل','ما وصلت','متى تنزل','متى ينزل','متى تصرف','متى الصرف','موعد نزول','كم مبلغ','تنقطع','هل استحق','ما يفتح','مايفتح','ما يدخل','مشكلة الدخول','نسيت كلمة المرور','نسيت الرمز','تسجيل الدخول','كلمة المرور','when will','when paid','how much','not received','not paid','did not receive','eligible','eligibility','login','password','sign in','not working','cannot access','can t access','can not access','bank account','bank details','استحقاق')}

class StudentAssistant:
    def __init__(self):
        self.topic_matcher = TibyanMatcher()
        self.knowledge_base = self.topic_matcher.knowledge_base
        self.topics = {t['topic_id']: t for t in self.knowledge_base}
        self.intents = json.loads((ROOT/'data'/'intents.json').read_text(encoding='utf-8'))
        self.references = json.loads((ROOT/'data'/'references.json').read_text(encoding='utf-8'))
        self.compiled = [(item, {tuple(preprocess_text(p).split()) for p in item['patterns_ar']+item['patterns_en']}) for item in self.intents]

    def respond(self, query, previous_topic=None):
        lang = detect_language(query)
        navigation = navigation_answer(query, lang)
        if navigation:
            return navigation
        tokens = tuple(preprocess_text(query).split())
        # Prefer an exact, distinctive full phrase over shorter partial rules.
        exact=[i for i, patterns in self.compiled if tokens in patterns]
        if len(exact)==1 and len(tokens)>1 and ' '.join(tokens) not in CONTEXT_ONLY:
            result=self.by_intent(exact[0]['intent_id'],lang)
            if exact[0]['intent_id']=='stipend_amount' and any(v in ' '.join(tokens) for v in ('اعمال','الاعمال','business')):
                result['answer']+=('\n\nتحدد فئة البرنامج المعتمدة لدى الجامعة أي المبلغين ينطبق على تخصص إدارة الأعمال.' if lang=='ar' else '\n\nThe official program classification determines which amount applies to Business Administration.')
            return result
        routed = self._route_specific(query, tokens, lang)
        if routed:
            return routed
        topic_result = self.topic_matcher.match(query)
        topic = topic_result['topic_id']
        # Rafid is the university's local name for its learning system.
        if topic is None and any(x in tokens for x in ('رافد','rafid')):
            topic = 7
        # Reuse context only when the utterance is short and matches a context-only rule.
        contextual = topic is None and topic_result['reason']=='no_keyword' and len(tokens)<=5 and previous_topic in self.topics
        candidates=[]
        for item, patterns in self.compiled:
            best=0
            for p in patterns:
                if not contains_phrase(tokens,p):
                    continue
                phrase=' '.join(p)
                is_context=phrase in CONTEXT_ONLY
                if is_context and not (topic==item['topic_id'] or (contextual and previous_topic==item['topic_id'])):
                    continue
                # Single-word rules need a topic anchor; distinctive multiword rules may resolve cross-topic overlaps.
                if len(p)==1 and topic!=item['topic_id'] and not (contextual and previous_topic==item['topic_id'] and is_context):
                    continue
                if contextual and topic is None and is_context and previous_topic!=item['topic_id']:
                    continue
                best=max(best, len(p)*10 + (2 if topic==item['topic_id'] else 0))
            if best:
                candidates.append((best,item))
        candidates.sort(key=lambda v:v[0], reverse=True)
        # Ambiguity is explicit: do not choose based on JSON order.
        if candidates:
            best,item=candidates[0]
            if len(candidates)>1 and candidates[1][0]==best:
                choices=[i for s,i in candidates if s==best]
                return self._clarify(lang, choices, topic)
            return self.by_intent(item['intent_id'], lang)
        if topic is not None:
            return self._clarify(lang,[i for i in self.intents if i['topic_id']==topic],topic)
        if topic_result['reason']=='ambiguous':
            msg='سؤالك يحتمل أكثر من موضوع. اكتب استفسارًا واحدًا وحدد الخدمة المطلوبة.' if lang=='ar' else 'Your question may refer to multiple topics. Please ask about one specific service.'
            return {'type':'clarify','topic_id':None,'intent_id':None,'answer':msg,'suggestions':[],'source':None}
        return {'type':'fallback','topic_id':None,'intent_id':None,'answer':FALLBACK[lang],'suggestions':[],'source':None}

    def _route_specific(self, query, tokens, lang):
        """Conservative explicit service/target rules before general phrase ranking."""
        text = re.sub(r'(?<!\S)لل(?=\w)', 'لال', ' '.join(tokens))
        def has(*phrases):
            return any(contains_phrase(tokens, tuple(preprocess_text(p).split())) for p in phrases)
        if has('بنر','بانر','البنر','البانر','جامعتي','banner','mybu') and has('باسورد','الباسورد','كلمة مرور','كلمة المرور','password','رمز الدخول') and has('نسيت','نسيان','استرجاع','استعادة','اعادة تعيين','forgot','reset','recover'):
            return self.by_intent('banner_password',lang)
        if has('مكافاة','المكافاة','مكافاه','المكافاه','stipend') and has('جمعه','الجمعه','سبت','السبت','اجازه','الاجازه','friday','saturday','weekend','holiday') and has('27','٢٧','موعد','متى','when','وافق','تصادف','falls'):
            return self.by_intent('stipend_weekend',lang)
        if has('حاسب','الحاسب','الحاسبات','علوم الحاسب','computer science','computing') and has('مكافاة','المكافاة','مكافاه','المكافاه','stipend','يعطون','يعطونا','راتب') and has('كم','how much','amount','monthly','كل شهر'):
            return self.by_intent('stipend_cs',lang)
        if not re.search(r'\b(?:احول|تحويل|التحويل|لالتحويل|للتحويل|احوّل|تحول|انقل|انتقل|transfer|switch)\b',text):
            return None
        # Never reinterpret a time, status or procedural request as GPA eligibility.
        if has('متى','موعد','نتيجة','نتائج','تحت الاجراء','كيف اقدم','when','result','status','how to apply'):
            return None
        if not has('معدل','معدلي','المعدل','gpa','كم','اقدر','can i','eligibility','minimum','شروط','كيف','how'):
            return None
        aliases={
            'transfer_cs':r'(?:كليه )?(?:علوم الحاسب|علوم الحاسبات|الحاسبات والمعلومات|الحاسبات|الحاسب|حاسب|الحاسوب|حاسوب|هندسه البرمجيات|تقنيه المعلومات|نظم المعلومات الحاسوبيه|computer science|computing|software engineering|information technology)',
            'transfer_engineering':r'(?:كليه )?(?:الهندسه|هندسه|engineering)(?! البرمجيات)',
            'transfer_science':r'(?:كليه )?(?:العلوم|علوم|الفيزياء|الكيمياء|الرياضيات|الاحياء|science|physics|chemistry)(?! الحاسب| الحاسبات| الطبيه)',
            'transfer_business':r'(?:كليه )?(?:الاعمال|اداره اعمال|المحاسبه|business|accounting)',
            'transfer_law':r'(?:كليه )?(?:الشريعه|القانون|قانون|law)',
            'transfer_education':r'(?:كليه )?(?:التربيه|education)',
            'transfer_arts':r'(?:كليه )?(?:الاداب|arts)',
            'transfer_applied':r'(?:الكليه )?(?:التطبيقيه|applied college)',
            'transfer_health_archive':r'(?:كليه )?(?:الطب|طب|الصيدله|صيدله|التمريض|تمريض|العلوم الطبيه التطبيقيه|medicine|pharmacy|nursing|applied medical sciences)',
        }
        targets=[]
        for key,pattern in aliases.items():
            if re.search(r'(?:^| )(?:الى |الي |ل|to )'+pattern+r'(?= |$)',text):
                targets.append(key)
        if len(targets)!=1:
            # A bare destination immediately after transfer verb (not after "from").
            targets=[k for k,p in aliases.items() if re.search(r'\b(?:احول|تحويل|التحويل|انقل|transfer|switch) (?:الى |to )?'+p+r'(?= |$)',text)]
        if len(targets)!=1:
            return None
        key=targets[0]
        result=self.by_intent(key,lang)
        # Personalized GPA comparison only for a clearly stated scientific origin,
        # explicit score, and two verified 1448 target thresholds.
        raw=(query or '').translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٫','0123456789.'))
        m=re.search(r'(?:معدلي|gpa)\s*(?:is|=|:)?\s*([0-9]+(?:[.,][0-9]+)?)',raw,re.I)
        scientific_origin=bool(re.search(r'\b(?:من|from) (?:كليه )?(?:العلوم|الحاسب|حاسب|الحاسبات|الهندسه|هندسه|science|computer science|engineering)(?= |$)',text))
        same_college=bool(re.search(r'\b(?:من|from) (?:داخل الكليه|within the college)',text))
        if m and scientific_origin and not same_college and not has('خارج الجامعة','جامعه اخرى','another university','external','من 5','out of 5','من ٥') and key in {'transfer_cs','transfer_engineering'}:
            score=float(m.group(1).replace(',','.'))
            # Avoid assuming different-college status for the same destination.
            origin_cs=bool(re.search(r'\b(?:من|from) (?:كليه )?(?:الحاسب|حاسب|الحاسبات|computer science)(?= |$)',text))
            origin_eng=bool(re.search(r'\b(?:من|from) (?:كليه )?(?:الهندسه|هندسه|engineering)(?= |$)',text))
            if 0<=score<=4 and not ((key=='transfer_cs' and origin_cs) or (key=='transfer_engineering' and origin_eng)):
                minimum=2.8 if key=='transfer_cs' else 2.5
                if lang=='ar':
                    lead=f'إذا كنت تدرس في كلية علمية أخرى بجامعة الباحة، فمعدلك {score:g} من 4 {"يحقق" if score>=minimum else "لا يحقق"} الحد الأدنى للمعدل ({minimum:g}) للتحويل من كلية علمية أخرى وفق دليل يوليو 2026. استيفاء المعدل وحده لا يضمن القبول.'
                else:
                    lead=f'If you study in another scientific college at Al-Baha University, your GPA of {score:g}/4 {"meets" if score>=minimum else "does not meet"} the {minimum:g} minimum for transfer from another scientific college under the July 2026 guide. Meeting the GPA threshold alone does not guarantee acceptance.'
                result['answer']=lead+'\n\n'+result['answer']
        return result

    def _clarify(self,lang,items,topic):
        text='حتى أساعدك بإجابة دقيقة، أي استفسار تقصد؟' if lang=='ar' else 'Which of these questions do you mean?'
        return {'type':'clarify','topic_id':topic,'intent_id':None,'answer':text,'source':None,'suggestions':[{'label':i['title_'+lang],'query':i['patterns_'+lang][0], 'intent_id':i['intent_id']} for i in items]}

    def by_intent(self,intent_id,lang='ar'):
        i=next(x for x in self.intents if x['intent_id']==intent_id)
        links = links_for(i['intent_id'], i['topic_id'])
        answer=i['answer_'+lang]
        if intent_id=='stipend_date':
            date,days=indicative_stipend()
            answer += (f'\n\nالموعد التقديري القادم: {date.isoformat()} (بعد {days} يومًا).' if lang=='ar' else f'\n\nNext indicative date: {date.isoformat()} (in {days} days).')
        return {'type':'answer','topic_id':i['topic_id'],'intent_id':i['intent_id'],'answer':answer,'source':links[0]['url'],'title':i['title_'+lang],'suggestions':[], 'links':links, 'evidence_status':i['evidence_status'], 'references':[self.references[k] for k in i['reference_ids']], 'reference_detail':i['reference_detail'], 'reviewed_on':i['reviewed_on']}
