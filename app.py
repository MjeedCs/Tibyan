"""Tibyan — bilingual academic student assistant."""
import base64
from html import escape
from pathlib import Path

import streamlit as st
from src.assistant import StudentAssistant
from src.academic_tools import term_gpa, cumulative_gpa, scheduled_lecture_absence, indicative_stipend, saudi_today, CALENDAR, GRADE_POINTS, calendar_status, DEFAULT_TEACHING_WEEKS
from src.cleaner import preprocess_text
from src.matcher import detect_language
from src.ui_catalog import QUICK_ACTIONS, TOPIC_META
from src.university_links import SERVICES

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
MARK = ASSETS / 'tibyan-mark.png'
st.set_page_config(page_title='Tibyan | تبيان', page_icon=str(MARK), layout='wide', initial_sidebar_state='auto')
st.markdown('<style>' + (ASSETS / 'style.css').read_text(encoding='utf-8') + '</style>', unsafe_allow_html=True)
MARK_URI = 'data:image/png;base64,' + base64.b64encode(MARK.read_bytes()).decode('ascii')

@st.cache_resource
def load_assistant():
    return StudentAssistant()

assistant = load_assistant()
if 'tibyan_messages' not in st.session_state:
    st.session_state.tibyan_messages = []
    st.session_state.tibyan_topic = None
    st.session_state.tibyan_category = None
if 'tibyan_view' not in st.session_state:
    st.session_state.tibyan_view = 'chat' if st.session_state.tibyan_messages else 'home'
if 'tibyan_language' not in st.session_state:
    st.session_state.tibyan_language = 'ar'
if 'confirm_reset' not in st.session_state:
    st.session_state.confirm_reset = False
if 'tibyan_scroll_request' not in st.session_state:
    st.session_state.tibyan_scroll_request = 1
    st.session_state.tibyan_scroll_pending = True


def tr(ar, en):
    return ar if st.session_state.tibyan_language == 'ar' else en


def direction():
    return tr('rtl', 'ltr')


def html(value):
    st.markdown(value, unsafe_allow_html=True)


def request_top():
    st.session_state.tibyan_scroll_request += 1
    st.session_state.tibyan_scroll_pending = True


def reset_scroll_if_requested():
    """Reset only on entry/navigation, never during ordinary widget edits or chat."""
    if not st.session_state.tibyan_scroll_pending:
        return
    st.session_state.tibyan_scroll_pending = False
    if st.session_state.tibyan_view == 'chat':
        return
    # Trusted, static code only. A unique integer distinguishes navigation events.
    # Delayed layout passes are bounded and cancel on any user interaction.
    st.html('<!-- scroll-request:' + str(int(st.session_state.tibyan_scroll_request)) + ' -->' + """<script>
    (() => {
      let canceled = false;
      const events = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
      const cancel = () => { canceled = true; };
      events.forEach(e => document.addEventListener(e, cancel, {capture:true, passive:true}));
      const reset = () => {
        if (canceled) return;
        document.querySelectorAll('[data-testid="stMain"], [data-testid="stAppViewContainer"], section.main').forEach(el => { el.scrollTop = 0; });
        if (document.scrollingElement) document.scrollingElement.scrollTop = 0;
      };
      reset();
      requestAnimationFrame(() => requestAnimationFrame(reset));
      setTimeout(reset, 120);
      setTimeout(reset, 350);
      setTimeout(() => events.forEach(e => document.removeEventListener(e, cancel, true)), 400);
    })();
    </script>""", unsafe_allow_javascript=True)


def new_chat():
    st.session_state.tibyan_messages = []
    st.session_state.tibyan_topic = None
    st.session_state.tibyan_category = None
    st.session_state.tibyan_view = 'home'
    st.session_state.confirm_reset = False
    request_top()


def request_reset():
    if st.session_state.tibyan_messages:
        st.session_state.confirm_reset = True
    else:
        new_chat()


def cancel_reset():
    st.session_state.confirm_reset = False


def show_view(view):
    st.session_state.confirm_reset = False
    st.session_state.tibyan_view = view
    st.session_state.tibyan_category = None
    request_top()


def append_answer(question, result):
    st.session_state.tibyan_messages.extend([
        {'role': 'user', 'answer': question},
        {'role': 'assistant', **result},
    ])
    st.session_state.confirm_reset = False
    st.session_state.tibyan_view = 'chat'
    st.session_state.tibyan_topic = result.get('topic_id')
    st.session_state.tibyan_category = None


def ask_intent(intent_id, question, lang=None):
    append_answer(question, assistant.by_intent(intent_id, lang or detect_language(question)))


def ask_question(question):
    question = question.strip()
    if question:
        append_answer(question, assistant.respond(question, st.session_state.tibyan_topic))


def select_category(topic_id):
    st.session_state.tibyan_category = topic_id
    request_top()


def clear_category():
    st.session_state.tibyan_category = None
    request_top()


def topic_label(topic):
    return topic['topic_name_' + st.session_state.tibyan_language]


def intent_label(intent):
    return intent['title_' + st.session_state.tibyan_language]


def transcript():
    parts = ['تبيان | Tibyan — Chat transcript', '']
    for msg in st.session_state.tibyan_messages:
        parts.append(('Student' if msg['role'] == 'user' else 'Tibyan') + ':')
        if msg.get('title'):
            parts.append(msg['title'])
        parts.append(msg['answer'])
        for link in msg.get('links', []):
            parts.append(link['ar'] + ' / ' + link['en'] + ': ' + link['url'])
        parts.append('')
    return '\n'.join(parts).encode('utf-8-sig')


def section(title, caption=''):
    html(f'<div class="section-heading" dir="{direction()}"><strong>{escape(title)}</strong><span>{escape(caption)}</span></div>')


def service_buttons(links, lang, in_sidebar=False):
    """Direct browser links, independent of widget registration and reruns."""
    allowed = {service['url'] for service in SERVICES.values()}
    anchors = []
    seen = set()
    for link in links:
        url = link.get('url')
        if url not in allowed or url in seen:
            continue
        seen.add(url)
        label = escape(link[lang])
        anchors.append(f'<a class="portal-link" href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer"><span>{label}</span><span aria-hidden="true">↗</span></a>')
    if anchors:
        layout = 'portal-links portal-sidebar' if in_sidebar else 'portal-links'
        html(f'<div class="{layout}" dir="{"rtl" if lang=="ar" else "ltr"}">{"".join(anchors)}</div>')


def sidebar():
    with st.sidebar:
        html(f'<div class="brand ui-{direction()}" dir="{direction()}"><img src="{MARK_URI}" alt="Tibyan"><div><div class="brand-name">{tr("تبيان", "Tibyan")}</div><div class="brand-tag">{tr("مساعدك الأكاديمي", "Academic companion")}</div></div></div>')
        st.radio('لغة الواجهة / Interface language', ['ar', 'en'], format_func=lambda x: 'العربية' if x == 'ar' else 'English', horizontal=True, key='tibyan_language', label_visibility='collapsed')
        st.button(tr('محادثة جديدة', 'New chat'), key='new_chat', icon=':material/add:', type='primary', use_container_width=True, on_click=request_reset)
        if st.session_state.confirm_reset:
            st.caption(tr('سيتم مسح المحادثة الحالية. احفظها أولًا إن أردت.', 'This clears the current conversation. Save it first if needed.'))
            cols = st.columns(2)
            with cols[0]:
                st.button(tr('تأكيد', 'Confirm'), key='confirm_reset_action', use_container_width=True, on_click=new_chat)
            with cols[1]:
                st.button(tr('إلغاء', 'Cancel'), key='cancel_reset', use_container_width=True, on_click=cancel_reset)
        html(f'<div class="side-label" dir="{direction()}">{tr("التنقل", "NAVIGATION")}</div>')
        with st.container(key='navigation'):
            for view, ar, en, icon in [('home','الرئيسية','Home','home'),('chat','المحادثة','Conversation','chat_bubble_outline'),('services','دليل الخدمات','Service directory','grid_view'),('tools','الأدوات الأكاديمية','Academic tools','calculate')]:
                st.button(tr(ar,en), key='nav_'+view, icon=f':material/{icon}:', type='primary' if st.session_state.tibyan_view==view else 'secondary', disabled=view=='chat' and not st.session_state.tibyan_messages, use_container_width=True, on_click=show_view, args=(view,))
        html(f'<div class="side-label" dir="{direction()}">{tr("بوابات الجامعة", "UNIVERSITY PORTALS")}</div>')
        service_buttons(list(SERVICES.values()), st.session_state.tibyan_language, in_sidebar=True)
        st.divider()
        if st.session_state.tibyan_messages:
            st.download_button(tr('حفظ المحادثة', 'Save conversation'), data=transcript(), file_name='tibyan_chat.txt', mime='text/plain', key='save_conversation', on_click='ignore', use_container_width=True)
        st.caption(tr('مشروع تعليمي مستقل · جامعة الباحة', 'Independent academic project · Al-Baha University'))


def mobile_navigation():
    # Same callbacks as the sidebar. Unique keys, visible on compact screens.
    with st.container(key='mobile_nav'):
        cols = st.columns(4)
        for col, (view, ar, en, icon) in zip(cols, [
            ('home','الرئيسية','Home','home'),
            ('chat','المحادثة','Chat','chat_bubble_outline'),
            ('services','الخدمات','Services','grid_view'),
            ('tools','الأدوات','Tools','calculate')]):
            with col:
                st.button(tr(ar,en), key='mobile_nav_'+view, icon=f':material/{icon}:',
                          type='primary' if st.session_state.tibyan_view==view else 'secondary',
                          disabled=view=='chat' and not st.session_state.tibyan_messages,
                          use_container_width=True, on_click=show_view, args=(view,))


def header():
    labels = {'home':tr('الرئيسية','Home'), 'chat':tr('المحادثة','Conversation'), 'services':tr('دليل الخدمات','Service directory'), 'tools':tr('الأدوات الأكاديمية','Academic tools')}
    html(f'<div class="topline ui-{direction()}" dir="{direction()}"><span class="crumb">{tr("تبيان", "Tibyan")} <span class="crumb-separator">/</span> {labels[st.session_state.tibyan_view]}</span><span class="status">{tr("مساعد أكاديمي", "Academic assistant")}</span></div>')


# Lightweight vector icons for the service directory.
ICONS = {
    1: '<path d="M4 19V5a2 2 0 0 1 2-2h14v16H6a2 2 0 0 0 0 4h14"/><path d="M8 7h8M8 11h6"/>',
    2: '<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 4V2h6v2M9 10h6m-6 5 2 2 4-4"/>',
    3: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    4: '<path d="m2 9 10-5 10 5-10 5L2 9Zm4 2v6c4 3 8 3 12 0v-6m4-2v7"/>',
    5: '<circle cx="12" cy="12" r="9"/><path d="m15 9-2 4-4 2 2-4 4-2Z"/>',
    6: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M16 10h5v5h-5a2.5 2.5 0 0 1 0-5Z"/>',
    7: '<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M8 21h8m-4-4v4M10 7l5 3-5 3Z"/>',
    8: '<path d="M6 2h8l4 4v16H6zM14 2v5h4M9 12h6m-6 4h6"/>',
}

def topic_icon(tid):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[tid]}</svg>'


def submit_home_question():
    query = st.session_state.get('tibyan_home_question', '')
    if isinstance(query, str) and query.strip():
        ask_question(query)


def home():
    html(f'''<div class="hero" dir="{direction()}">
      <img class="hero-mark" src="{MARK_URI}" alt="Tibyan">
      <div class="hero-copy"><div class="eyebrow">{tr('تبيان · جامعة الباحة','TIBYAN · AL-BAHA UNIVERSITY')}</div>
      <h1>{tr('كيف أقدر أساعدك اليوم؟','How can I help today?')}</h1>
      <p>{tr('اسأل عن خدماتك الجامعية بالعربية أو الإنجليزية، أو اختر أحد الأسئلة المقترحة للبدء.','Ask about student services in Arabic or English, or choose a suggested question to get started.')}</p></div>
      </div>''')
    # A normal form near the top avoids the bottom chat widget taking focus on entry.
    with st.container(key='home_ask'):
        with st.form('home_question_form', clear_on_submit=True, border=False):
            st.text_input(tr('اسأل تبيان','Ask Tibyan'), placeholder=tr('اكتب سؤالك هنا…','Type your question…'),
                          key='tibyan_home_question', max_chars=1000)
            st.form_submit_button(tr('إرسال السؤال','Send question'), type='primary',
                                  use_container_width=True, on_click=submit_home_question)
    section(tr('أسئلة شائعة','Popular questions'), tr('اختر سؤالًا للبدء','Choose a question to start'))
    columns = st.columns(2)
    for idx, (intent_id, ar, en) in enumerate(QUICK_ACTIONS):
        question = tr(ar, en)
        with columns[idx % 2], st.container(key='quick_card_'+intent_id):
            st.button(question, key='quick_'+intent_id, icon=':material/arrow_outward:', use_container_width=True, on_click=ask_intent, args=(intent_id, question, st.session_state.tibyan_language))
    with st.container(key='directory_cta'):
        html(f'<div class="directory-intro" dir="{direction()}"><strong>{tr("تبحث عن خدمة أخرى؟", "Looking for another service?")}</strong><p>{tr("تصفح المجالات الثمانية وابحث عن الاستفسار المناسب.", "Explore all eight topics and find the right question.")}</p></div>')
        st.button(tr('استكشف دليل الخدمات','Explore service directory'), key='open_directory', icon=':material/grid_view:', use_container_width=True, on_click=show_view, args=('services',))
    st.button(tr('حاسبات المعدل والغياب والتقويم','GPA, absence and calendar tools'), key='open_tools', icon=':material/calculate:', use_container_width=True, on_click=show_view, args=('tools',))
    section(tr('بوابات الجامعة','University portals'), tr('روابط مباشرة','Direct links'))
    service_buttons(list(SERVICES.values()), st.session_state.tibyan_language)


def directory():
    html(f'<div class="page-intro" dir="{direction()}"><h1>{tr("دليل الخدمات", "Service directory")}</h1><p>{tr("ابحث عن استفسارك، أو اختر أحد المجالات الجامعية.", "Search for a question or choose a student service.")}</p></div>')
    search = st.text_input(tr('ابحث عن خدمة', 'Search services'), placeholder=tr('مثال: المكافأة، التدريب...', 'e.g. stipend, internship...'), key='service_search')
    needle = preprocess_text(search)
    if needle:
        results=[]
        for topic in assistant.knowledge_base:
            tid=topic['topic_id']
            topic_text=preprocess_text(topic['topic_name_ar']+' '+topic['topic_name_en'])
            for item in assistant.intents:
                if item['topic_id']!=tid:
                    continue
                terms=preprocess_text(' '.join([item['title_ar'],item['title_en'],*item['patterns_ar'],*item['patterns_en']]))
                if needle in topic_text or needle in terms:
                    results.append(item)
        section(tr('نتائج البحث','Search results'), tr(f'{len(results)} نتيجة',f'{len(results)} results'))
        if not results:
            st.caption(tr('لا توجد نتائج. جرّب كلمة أخرى أو امسح البحث لعرض جميع الخدمات.', 'No results. Try another term or clear the search to see all services.'))
        for item in results:
            st.button(intent_label(item), key='side_'+item['intent_id'], use_container_width=True, on_click=ask_intent, args=(item['intent_id'],intent_label(item),st.session_state.tibyan_language))
        return
    category_panel()
    for start in range(0, len(assistant.knowledge_base), 2):
        cols = st.columns(2)
        for col, topic in zip(cols, assistant.knowledge_base[start:start+2]):
            tid = topic['topic_id']
            _, ar, en = TOPIC_META[tid]
            count = sum(i['topic_id']==tid for i in assistant.intents)
            selected = st.session_state.tibyan_category == tid
            with col, st.container(key=f'topic_card_{tid}'):
                html(f'<div class="topic-content {"selected" if selected else ""}" dir="{direction()}"><div class="topic-top"><div class="topic-icon tone-{tid%2}">{topic_icon(tid)}</div><span class="topic-count">{count} {tr("أسئلة", "questions")}</span></div><div class="topic-label">{escape(topic_label(topic))}</div><div class="topic-detail">{escape(tr(ar,en))}</div></div>')
                st.button(tr('عرض الاستفسارات','Explore questions'), key=f'topic_{tid}', type='primary' if selected else 'secondary', use_container_width=True, on_click=select_category, args=(tid,))


def category_panel():
    tid = st.session_state.tibyan_category
    if tid is None:
        return
    section(topic_label(assistant.topics[tid]), tr('اختر استفسارك','Choose a question'))
    with st.container(border=True, key='category_panel'):
        st.button(tr('إغلاق القائمة','Close list'), key='close_topic', on_click=clear_category)
        cols = st.columns(2)
        for idx, intent in enumerate(i for i in assistant.intents if i['topic_id']==tid):
            with cols[idx % 2]:
                st.button(intent_label(intent), key='category_'+intent['intent_id'], use_container_width=True, on_click=ask_intent, args=(intent['intent_id'], intent_label(intent), st.session_state.tibyan_language))


def render_message(msg):
    is_user = msg['role'] == 'user'
    lang = detect_language(msg['answer'])
    marker = 'message-rtl' if lang == 'ar' else 'message-ltr'
    name = ('أنت' if lang == 'ar' else 'You') if is_user else ('تبيان' if lang == 'ar' else 'Tibyan')
    avatar = ':material/person:' if is_user else str(MARK)
    with st.chat_message(msg['role'], avatar=avatar):
        html(f'<div class="message-label {marker} {"message-user" if is_user else "message-assistant"}">{name}</div>')
        if msg.get('title'):
            html(f'<div class="answer-title" dir="{"rtl" if lang=="ar" else "ltr"}">{escape(msg["title"])}</div>')
        if is_user:
            # Render student input as plain text, never as injected Markdown/HTML.
            st.text(msg['answer'])
        else:
            st.markdown(msg['answer'])
        if msg.get('intent_id') in {'gpa','attendance','absence_calculation','denial','absence_warning','stipend_date','calendar','grade_scale','registration_date'}:
            st.caption('الأدوات الأكاديمية متاحة من القائمة الجانبية.' if lang=='ar' else 'Academic tools are available in the sidebar.')
        if msg.get('links'):
            html(f'<div class="link-heading" dir="{"rtl" if lang=="ar" else "ltr"}">{"انتقل إلى الخدمة" if lang=="ar" else "Open the service"}</div>')
            service_buttons(msg['links'], lang)


def conversation():
    html(f'<div class="chat-title" dir="{direction()}"><img src="{MARK_URI}" alt="Tibyan"><div><strong>{tr("محادثتك مع تبيان", "Your conversation with Tibyan")}</strong><small>{tr("اسأل بالعربية أو الإنجليزية · يمكن متابعة السؤال نفسه", "Arabic or English · Follow-up questions supported")}</small></div></div>')
    for msg in st.session_state.tibyan_messages:
        render_message(msg)
    last = st.session_state.tibyan_messages[-1]
    if last.get('intent_id') in {'gpa','grade_scale','attendance','absence_calculation','denial','absence_warning','stipend_date','calendar','registration_date','exam_schedule','finals_second','withdraw_deadline'}:
        st.button(tr('فتح الأدوات الأكاديمية','Open academic tools'), key='chat_open_tools', icon=':material/calculate:', use_container_width=True, on_click=show_view, args=('tools',))
    if last.get('suggestions'):
        section(tr('حدد استفسارك','Clarify your question'))
        cols = st.columns(2)
        for idx, suggestion in enumerate(last['suggestions']):
            with cols[idx % 2]:
                st.button(suggestion['label'], key='clarify_'+suggestion['intent_id'], use_container_width=True, on_click=ask_intent, args=(suggestion['intent_id'], suggestion['label']))
    elif last.get('type') == 'answer' and last.get('topic_id'):
        related = [i for i in assistant.intents if i['topic_id']==last['topic_id'] and i['intent_id']!=last.get('intent_id')][:3]
        if related:
            section(tr('قد يهمك أيضًا','You might also ask'))
            cols = st.columns(len(related))
            for col, intent in zip(cols, related):
                with col:
                    st.button(intent_label(intent), key='related_'+intent['intent_id'], use_container_width=True, on_click=ask_intent, args=(intent['intent_id'], intent_label(intent), st.session_state.tibyan_language))
    elif last.get('type') == 'fallback':
        st.caption(tr('جرّب سؤالًا من دليل الخدمات أو أعد صياغة استفسارك.', 'Try the service directory or rephrase your question.'))



def academic_tools():
    html(f'<div class="page-intro" dir="{direction()}"><h1>{tr("الأدوات الأكاديمية", "Academic tools")}</h1><p>{tr("احسب معدلك وغيابك وخطط لمواعيدك. لا تُرسل أي بيانات شخصية.","Calculate GPA and absence and plan dates without personal data.")}</p></div>')
    choice=st.radio(tr('اختر الأداة','Choose a tool'), ['gpa','absence','calendar'], format_func=lambda v: {'gpa':tr('المعدل','GPA'),'absence':tr('الغياب','Absence'),'calendar':tr('التقويم والمكافأة','Calendar & stipend')}[v], horizontal=True,key='academic_tool')
    if choice=='gpa':
        scale=st.selectbox(tr('سلم المعدل','GPA scale'),[4,5],key='gpa_scale')
        mode=st.radio(tr('نوع الحساب','Calculation'),['term','cumulative'],format_func=lambda v: tr('فصلي','Term') if v=='term' else tr('تراكمي متوقع','Projected cumulative'),horizontal=True,key='gpa_mode')
        if mode=='term':
            n=int(st.number_input(tr('عدد المقررات','Number of courses'),min_value=1,max_value=15,value=5,step=1,key='course_count'))
            courses=[]
            for i in range(n):
                c1,c2=st.columns(2)
                with c1: hours=st.number_input(tr(f'وحدات المقرر {i+1}',f'Course {i+1} credits'),min_value=1,max_value=12,value=3,step=1,key=f'credit_{i}')
                with c2: grade=st.selectbox(tr(f'تقدير المقرر {i+1}',f'Course {i+1} grade'),list(GRADE_POINTS),key=f'grade_{i}')
                courses.append((hours,grade))
            value=term_gpa(courses,scale)
        else:
            c1,c2=st.columns(2)
            with c1:
                oh=st.number_input(tr('الساعات السابقة المحتسبة','Previously counted credits'),min_value=0,max_value=300,value=45,step=1,key='old_hours')
                nh=st.number_input(tr('ساعات الفصل الجديد','New term credits'),min_value=1,max_value=40,value=15,step=1,key='new_hours')
            with c2:
                og=st.number_input(tr('المعدل السابق','Previous GPA'),min_value=0.0,max_value=float(scale),value=min(4.0,float(scale)),step=.01,key=f'old_gpa_{scale}')
                ng=st.number_input(tr('المعدل الفصلي المتوقع','Expected term GPA'),min_value=0.0,max_value=float(scale),value=min(4.5,float(scale)),step=.01,key=f'new_gpa_{scale}')
            value=cumulative_gpa(oh,og,nh,ng,scale)
        st.metric(tr('المعدل المحسوب','Calculated GPA'),f'{value:.2f} / {scale}')
        st.caption(tr('تقدير حسابي حسب الوحدات المحتسبة؛ المقررات المعادة وغير المكتملة قد تغير النتيجة الرسمية.','Estimate using counted credits; repeats and incomplete courses may change the official GPA.'))
    elif choice=='absence':
        st.caption(tr('أدخل جدول محاضرات المقرر في فصل واحد، بما فيه النظري والعملي. استخدم مدة المحاضرة الفعلية.','Enter the actual lecture schedule for one semester, including theory and labs.'))
        c1,c2=st.columns(2)
        with c1:
            weekly=int(st.number_input(tr('المحاضرات في الأسبوع','Lectures per week'),min_value=1,max_value=12,value=1,step=1,key='absence_weekly'))
        with c2:
            weeks=int(st.number_input(tr('أسابيع الدراسة الفعلية','Teaching weeks'),min_value=1,max_value=30,value=DEFAULT_TEACHING_WEEKS,step=1,key='absence_weeks'))
        st.caption(tr('15 أسبوعًا قيمة افتراضية قابلة للتعديل؛ استخدم عدد أسابيع تدريس مقررك.','15 weeks is an editable default; use the teaching weeks for your course.'))
        mode=st.radio(tr('مدة المحاضرات','Lecture duration'),['equal','mixed'],format_func=lambda v: tr('متساوية','Equal lengths') if v=='equal' else tr('مختلفة','Different lengths'),horizontal=True,key='absence_mode')
        slots=[]
        try:
            if mode=='equal':
                duration=st.number_input(tr('مدة المحاضرة الواحدة (بالساعات)','Hours per lecture'),min_value=0.25,max_value=12.0,value=3.0,step=.25,key='absence_duration')
                c1,c2=st.columns(2)
                with c1: u=int(st.number_input(tr('عدد المحاضرات التي غبتها دون عذر','Unexcused missed lectures'),min_value=0,max_value=500,value=0,step=1,key='absence_u_count'))
                with c2: e=int(st.number_input(tr('عدد المحاضرات التي غبتها بعذر مقبول','Accepted excused missed lectures'),min_value=0,max_value=500,value=0,step=1,key='absence_e_count'))
                with st.expander(tr('تعديل للمحاضرات الملغاة (اختياري)','Adjust for canceled lectures (optional)')):
                    removed=int(st.number_input(tr('محاضرات ملغاة غير معوضة ومستبعدة من الحساب','Canceled, unreplaced lectures excluded from the official total'),min_value=0,max_value=360,value=0,step=1,key='absence_excluded'))
                    st.caption(tr('لا تخصم المحاضرات الملغاة إلا إذا كانت مستبعدة من إجمالي ساعات المقرر المعتمد. لا تخصمها مرة أخرى إذا عدلت الأسابيع بسببها.','Subtract only meetings excluded from the official total; do not subtract them twice if already excluded by adjusting weeks.'))
                slots.append((weekly,duration,removed,u,e))
            else:
                st.caption(tr('حدد مدة كل محاضرة أسبوعية وغيابك عنها.','Set each weekly lecture duration and your absences for that lecture.'))
                for i in range(weekly):
                    with st.container(border=True):
                        st.markdown(tr(f'**المحاضرة الأسبوعية {i+1}**',f'**Weekly lecture {i+1}**'))
                        d=st.number_input(tr('مدة المحاضرة بالساعات','Lecture duration in hours'),min_value=0.25,max_value=12.0,value=2.0,step=.25,key=f'absence_slot_duration_{i}_{weekly}')
                        c1,c2=st.columns(2)
                        with c1:
                            u=int(st.number_input(tr('عدد الغيابات دون عذر','Unexcused absences'),min_value=0,max_value=500,value=0,step=1,key=f'absence_slot_u_{i}'))
                        with c2:
                            e=int(st.number_input(tr('عدد الغيابات بعذر مقبول','Accepted excused absences'),min_value=0,max_value=500,value=0,step=1,key=f'absence_slot_e_{i}'))
                        with st.expander(tr('محاضرات ملغاة (اختياري)','Canceled lectures (optional)')):
                            removed=int(st.number_input(tr('محاضرات ملغاة غير معوضة ومستبعدة من الحساب','Canceled, unreplaced lectures excluded from the official total'),min_value=0,max_value=30,value=0,step=1,key=f'absence_slot_excluded_{i}'))
                            st.caption(tr('لا تخصم المحاضرات المعوضة أو التي لا تزال ضمن الإجمالي المعتمد، ولا تكرر خصم الأسابيع.','Do not subtract replaced meetings, meetings still counted officially, or weeks already excluded.'))
                        slots.append((1,d,removed,u,e))
            result, groups=scheduled_lecture_absence(weeks,slots)
            c1,c2=st.columns(2)
            with c1:
                st.metric(tr('إجمالي الغياب','Total absence'),f"{result['absence_pct']:.2f}%")
                st.metric(tr('غياب دون عذر','Unexcused absence'),f"{result['unexcused_pct']:.2f}%")
                st.metric(tr('غياب بعذر','Excused absence'),f"{result['excused_pct']:.2f}%")
            with c2:
                st.metric(tr('الحضور','Attendance'),f"{result['attendance_pct']:.2f}%")
                st.metric(tr('المحاضرات التي غبتها','Missed lectures'),f"{result['missed']} / {result['planned']}")
                st.metric(tr('إجمالي المحاضرات','Total scheduled lectures'),str(result['planned']))
            st.caption(tr(f"إجمالي ساعات الدوام للمقرر: {result['total_hours']:g} ساعة",f"Total course contact hours: {result['total_hours']:g} hours"))
            if result['unexcused_denied'] and result['total_denied']:
                status_message=tr('بلغت حدي الحرمان: 25% دون عذر و50% إجمالًا.','Both denial thresholds reached: 25% unexcused and 50% total.')
            elif result['unexcused_denied']:
                status_message=tr('بلغت حد الحرمان بسبب الغياب دون عذر (25%).','Unexcused denial threshold reached (25%).')
            elif result['total_denied']:
                status_message=tr('بلغت حد الحرمان بسبب إجمالي الغياب (50%) حتى مع الأعذار المقبولة.','Total absence denial threshold reached (50%), even with accepted excuses.')
            elif result['status']=='warning':
                status_message=tr('بلغت حد إنذار الغياب دون عذر (20%).','Unexcused absence warning threshold reached (20%).')
            else:
                status_message=tr('أقل من حدود الإنذار والحرمان.','Below warning and denial thresholds.')
            html(f'<div class="absence-status {result["status"]}" dir="{direction()}">{escape(status_message)}</div>')
            section(tr('كم غياب باقي لي؟','How many absences remain?'))
            st.caption(tr('الإنذار 20% دون عذر، والحرمان عند 25% دون عذر أو 50% إجمالًا.','Warning at 20% unexcused; denial at 25% unexcused or 50% total.'))
            for i, allowance in enumerate(result['remaining']):
                with st.container(border=True):
                    if mode=='mixed':
                        st.markdown(tr(f'**المحاضرة الأسبوعية {i+1}** ({float(groups[i][1]):g} ساعة)',f'**Weekly lecture {i+1}** ({float(groups[i][1]):g} hours)'))
                    c1,c2=st.columns(2)
                    with c1:
                        st.metric(tr('متبقي دون عذر قبل الحرمان','Unexcused remaining before denial'),str(allowance['safe_unexcused']))
                    with c2:
                        st.metric(tr('متبقي بعذر قبل الحرمان','Excused remaining before denial'),str(allowance['safe_excused']))
                    def next_event(n, reached_ar, reached_en):
                        if n is None: return tr('لن يبلغ الحد ضمن المحاضرات المتبقية','Not reached within remaining lectures')
                        if n==0: return tr(reached_ar,reached_en)
                        return tr(f'بعد {n} محاضرة إضافية',f'After {n} additional lecture(s)')
                    st.markdown(tr('**الإنذار دون عذر:** ','**Unexcused warning:** ')+next_event(allowance['until_warning'],'بلغت حد الإنذار','Warning threshold reached'))
                    st.markdown(tr('**الحرمان إذا كان الغياب القادم دون عذر:** ','**Denial if future absences are unexcused:** ')+next_event(allowance['until_denial_unexcused'],'بلغت حد الحرمان','Denial threshold reached'))
                    st.markdown(tr('**الحرمان إذا كان الغياب القادم بعذر:** ','**Denial if future absences are excused:** ')+next_event(allowance['until_denial_excused'],'بلغت حد الحرمان','Denial threshold reached'))
            st.caption(tr('الأعداد سيناريوهات بديلة وليست رصيدين يُجمعان؛ كل غياب يدخل في الإجمالي.','Counts are alternative scenarios, not additive allowances; every absence counts toward the total.'))
            if mode=='mixed':
                st.caption(tr('كل بطاقة تفترض الغياب عن المحاضرة المحددة فقط؛ لا تجمع الأعداد بين البطاقات.','Each card assumes absences only in that weekly slot; do not add counts across cards.'))
        except ValueError:
            st.error(tr('عدد المحاضرات الملغاة أو التي غبتها لا يمكن أن يتجاوز العدد المقرر، ويجب وجود محاضرات مجدولة.','Canceled or missed lectures cannot exceed scheduled lectures; at least one scheduled lecture is required.'))
        st.caption(tr('النتائج إرشادية؛ يعتمد القرار الرسمي على سجل الحضور والأعذار المعتمدة.','Estimates only; the official decision depends on attendance records and accepted excuses.'))
    else:
        d,days=indicative_stipend()
        st.metric(tr('موعد المكافأة المتوقع (غير رسمي)','Indicative stipend date (unofficial)'),d.isoformat())
        st.caption(tr(f'باقي {days} يومًا على يوم 27 المعتاد؛ ليس إعلان صرف أو ضمانًا، ولا تُعدل العطلات تلقائيًا.',f'{days} days to the usual 27th; not an announcement or guarantee. No automatic holiday adjustment.'))
        section(tr('التقويم الجامعي – 1448هـ','Academic calendar – 1448 AH'),tr('مواعيد الفصلين الدراسيين','Dates for both semesters'))
        for ar,en,start,end in CALENDAR:
            status={'past':tr('انتهى','Past'),'upcoming':tr('قادم','Upcoming'),'active':tr('اليوم أو جارٍ','Today or ongoing')}[calendar_status(start,end)]
            st.markdown(f'**{tr(ar,en)}** — {start}'+(f' / {end}' if end!=start else '')+f' · {status}')
        st.caption(tr('مواعيد العام الجامعي 1448هـ؛ لا تتحدث تلقائيًا.','Dates for 1448 AH; not automatically updated.'))
        service_buttons([SERVICES['university'],SERVICES['banner']],st.session_state.tibyan_language)

sidebar()
header()
mobile_navigation()
if st.session_state.tibyan_view == 'chat' and st.session_state.tibyan_messages:
    conversation()
elif st.session_state.tibyan_view == 'services':
    directory()
elif st.session_state.tibyan_view == 'tools':
    academic_tools()
else:
    home()
html(f'<div class="note" dir="{direction()}">{tr("تبيان · مساعد أكاديمي مستقل · لا يتصل بحسابك الجامعي.","Tibyan · Independent academic assistant · No access to student accounts.")}</div>')
def submit_chat():
    # Callbacks execute before the next render, so only one run is needed.
    query = st.session_state.get('tibyan_chat_input')
    if isinstance(query, str) and query.strip():
        ask_question(query)


if st.session_state.tibyan_view == 'chat':
    st.chat_input(tr('اكتب سؤالك هنا…', 'Type your question…'), max_chars=1000,
                  key='tibyan_chat_input', on_submit=submit_chat)
reset_scroll_if_requested()
