"""Central directory for official university navigation links (not policy citations)."""
from src.cleaner import preprocess_text

SERVICES = {
    'blackboard': {'url': 'https://lms.bu.edu.sa/', 'ar': 'البلاك بورد | رافد', 'en': 'Blackboard | Rafid', 'icon': '◈'},
    'banner': {'url': 'https://banner.bu.edu.sa/', 'ar': 'جامعتي | بنر', 'en': 'myBU | Banner', 'icon': '▦'},
    'university': {'url': 'https://portal.bu.edu.sa/ar/home', 'ar': 'بوابة جامعة الباحة', 'en': 'Al-Baha University portal', 'icon': '↗'},
}
# First link is the most relevant destination, remaining links are relevant related services.
BANNER_INTENTS = {'crn_registration','transfer_result','postgrad_registration','excellence_stipend','register','drop','schedule','postpone','grades','gpa','attendance','iban','stipend_missing','transcript','enrollment_letter','certificate','document_language','warning','course_choice','credit_load','withdraw_course','withdraw_term','prerequisite','full_section','schedule_conflict','readmission','internal_transfer','extra_chance','stipend_status','stipend_deductions','iban_format','transcript_difference','certificate_error','lost_certificate','document_verification','graduation_clearance','withdraw_deadline'}
BANNER_INTENTS.update({'college_restriction','department_restriction','campus_restriction','registration_plan','new_student_schedule','new_student_credentials','iban_correction','stipend_contact','email_activation','advisor_missing','transfer_pending','after_transfer','postpone_vs_withdraw','student_transport','advisor'})
BOTH_INTENTS = {'missing_course'}

def service_ids(intent_id, topic_id=None):
    if intent_id in BOTH_INTENTS:
        return ('blackboard','banner','university')
    if intent_id in {'new_student_credentials','email_activation','banner_password','stipend_cs'}:
        return ('banner','university')
    if topic_id == 7:
        return ('blackboard','university')
    if intent_id in BANNER_INTENTS or (intent_id.startswith('transfer_') and intent_id not in {'transfer_dates'}):
        return ('banner','university')
    if intent_id in {'registration_date','exam_schedule','excuse','denial','stipend_amount','stipend_eligibility','stipend_date','advisor','study_plan'}:
        return ('university','banner')
    return ('university',)


def links_for(intent_id, topic_id=None):
    return [dict(id=k, **SERVICES[k]) for k in service_ids(intent_id, topic_id)]

# Explicit navigation requests only; do not override substantive questions.
ALIASES = {
    'blackboard': ('رابط البلاك بورد','رابط البلاكبورد','رابط بلاك بورد','رابط رافد','رابط البلاك بورد جامعة الباحة','ابغى رابط البلاك بورد','ابي رابط البلاكبورد','اعطيني رابط البلاك بورد','blackboard link','rafid link','blackboard url','link to blackboard','كيف ادخل البلاك بورد','كيف ادخل البلاكبورد','كيف ادخل رافد','how do i access blackboard'),
    'banner': ('رابط بنر','رابط بانر','رابط البنر','رابط البانر','رابط بنر جامعة الباحة','ابغى رابط بنر','ابي رابط بنر','رابط الخدمات الذاتية','banner link','banner url','link to banner','self service link','رابط جامعتي','ابي رابط البانر','ابغى رابط البانر','كيف ادخل بنر','كيف ادخل بانر','كيف ادخل البنر','كيف ادخل البانر','mybu link','my bu link','how do i access banner'),
    'university': ('رابط الجامعة','رابط موقع الجامعة','موقع الجامعة','موقع جامعة الباحة','رابط جامعة الباحة','رابط الموقع الرئيسي','رابط موقع جامعة الباحة','university website','university link','al baha university website','university homepage'),
}
LOOKUP = {preprocess_text(q): k for k, qs in ALIASES.items() for q in qs}

def navigation_answer(query, lang):
    normalized = preprocess_text(query)
    for ending in (" لو سمحت", " من فضلك", " please"):
        if normalized.endswith(ending):
            normalized = normalized[:-len(ending)].strip()
    if normalized.startswith("please "):
        normalized = normalized[7:]
    key = LOOKUP.get(normalized)
    if not key:
        return None
    service = SERVICES[key]
    label = service[lang]
    msg = (f'تفضل، يمكنك الانتقال إلى {label} عبر الزر أدناه. ' + ('إذا واجهت مشكلة في فتح الرابط، انتقل إلى موقع الجامعة وابحث عن الخدمة ضمن الخدمات الإلكترونية.' if key != 'university' else 'يمكنك استعراض الأخبار والإعلانات والخدمات الإلكترونية من الموقع.')) if lang == 'ar' else (f'Open {label} using the button below. ' + ('If the link does not open, visit the university homepage and locate the service in its electronic services.' if key != 'university' else 'Browse announcements and electronic services there.'))
    ids = [key] if key == 'university' else [key,'university']
    return {'type':'answer','topic_id':7 if key=='blackboard' else None,'intent_id':None,'answer':msg,'title':label,'source':service['url'],'suggestions':[], 'links':[dict(id=k,**SERVICES[k]) for k in ids]}
