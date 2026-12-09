"""Execute the real app code against a minimal Streamlit test double.
Checks callbacks, session state, rendered content and links, not frontend layout or Streamlit itself.
"""
import unittest
import runpy
from pathlib import Path
from unittest.mock import patch
import sys
import types
from contextlib import nullcontext
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parents[1]

class PortalParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.current=None
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a' and attrs.get('class')=='portal-link':
            self.current=['',attrs['href']]
    def handle_data(self,data):
        if self.current is not None: self.current[0]+=data
    def handle_endtag(self,tag):
        if tag=='a' and self.current is not None:
            self.links.append(tuple(self.current)); self.current=None

class Session(dict):
    __getattr__=dict.__getitem__
    __setattr__=dict.__setitem__

class FakeStreamlit(types.ModuleType):
    def __init__(self):
        super().__init__('streamlit')
        self.session_state=Session()
        self.sidebar=nullcontext()
        self.clear()
    def clear(self):
        self.buttons={}; self.links=[]; self.content=[]; self.downloads=[]; self.inputs=[]; self.scripts=[]
    def set_page_config(self,**kwargs): self.config=kwargs
    def cache_resource(self,fn): return fn
    def markdown(self,s,**kwargs):
        self.content.append(s)
        if kwargs.get('unsafe_allow_html'):
            parser=PortalParser(); parser.feed(s); self.links.extend(parser.links)
    def html(self,s,**kwargs): self.scripts.append((s,kwargs))
    def form(self,*args,**kwargs): return nullcontext()
    def form_submit_button(self,label,**kwargs): return self.button(label,key="home_form_submit",**kwargs)
    def text(self,s,**kwargs): self.content.append(s)
    def caption(self,s,**kwargs): self.content.append(s)
    def divider(self): pass
    def container(self,**kwargs): return nullcontext()
    def expander(self,*args,**kwargs): return nullcontext()
    def columns(self,n): return [nullcontext() for _ in range(n)]
    def chat_message(self,*args,**kwargs): return nullcontext()
    def radio(self,*args,**kwargs): return self.session_state.get(kwargs['key'],args[1][0])
    def selectbox(self,*args,**kwargs): return self.session_state.get(kwargs['key'],args[1][0])
    def number_input(self,*args,**kwargs): return self.session_state.get(kwargs['key'],kwargs['value'])
    def metric(self,label,value,**kwargs): self.content.append(f'{label}: {value}')
    def error(self,s,**kwargs): self.content.append(s)
    def text_input(self,*args,**kwargs): return self.session_state.get(kwargs['key'],'')
    def button(self,label,**kwargs):
        key=kwargs.get('key',label)
        if key in self.buttons: raise AssertionError('duplicate button '+key)
        self.buttons[key]=(label,kwargs)
        return False
    def link_button(self,label,url,**kwargs): self.links.append((label,url))
    def download_button(self,label,**kwargs): self.downloads.append(kwargs)
    def chat_input(self,*args,**kwargs): self.inputs.append(kwargs); return None
    def rerun(self): raise AssertionError("Unexpected manual rerun")
    def click(self,key):
        _,opts=self.buttons[key]
        assert not opts.get('disabled'),key
        opts['on_click'](*opts.get('args',()))

class UIFlowTests(unittest.TestCase):
    def setUp(self): self.st=FakeStreamlit(); self.render()
    def render(self):
        self.st.clear()
        with patch.dict(sys.modules,{'streamlit':self.st}):
            self.app=runpy.run_path(str(ROOT/'app.py'))
    def test_home_and_all_categories(self):
        self.st.click("open_directory"); self.render()
        for tid in range(1,9):
            self.st.click('topic_'+str(tid)); self.render()
            self.assertEqual(self.st.session_state.tibyan_category,tid)
            self.assertTrue(any(k.startswith('category_') for k in self.st.buttons))
            self.st.click('close_topic'); self.render()
            self.assertIsNone(self.st.session_state.tibyan_category)
    def test_all_shortcuts_in_both_languages(self):
        from src.ui_catalog import QUICK_ACTIONS
        for lang in ('ar','en'):
            self.st.session_state.tibyan_language=lang
            for i,ar,en in QUICK_ACTIONS:
                self.render(); self.st.click('quick_'+i); self.render()
                self.assertEqual(self.st.session_state.tibyan_messages[-1]['intent_id'],i)
                self.assertEqual(self.st.session_state.tibyan_view,'chat')
                self.st.click('nav_home'); self.render()
    def test_navigation_and_download(self):
        self.st.click('quick_register'); self.render()
        before=list(self.st.session_state.tibyan_messages)
        self.assertIn('https://banner.bu.edu.sa/',[url for _,url in self.st.links])
        self.assertTrue(self.st.downloads)
        self.assertIn('Tibyan',self.st.downloads[0]['data'].decode('utf-8-sig'))
        self.st.click('nav_home'); self.render(); self.st.click('nav_chat'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages,before)
        self.st.click('new_chat'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages,before)
        self.st.click('confirm_reset_action'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages,[])
        self.assertEqual(self.st.session_state.tibyan_view,'home')
    def test_clarification_and_followup(self):
        self.app['ask_question']('المكافأة'); self.render()
        self.assertIn('clarify_stipend_date',self.st.buttons)
        self.st.click('clarify_stipend_date'); self.render()
        self.app['ask_question']('ما نزلت'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages[-1]['intent_id'],'stipend_missing')
    def test_search_and_english(self):
        self.st.session_state.tibyan_language='en'
        self.st.click('nav_services'); self.render()
        self.st.session_state.service_search='internship'; self.render()
        self.assertIn('side_internship_apply',self.st.buttons)
        self.assertNotIn('side_iban',self.st.buttons)
        self.st.click('side_internship_apply'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages[-1]['title'],'Apply for internship')
    def test_empty_and_fallback(self):
        self.app['ask_question']('   '); self.assertEqual(self.st.session_state.tibyan_messages,[])
        self.app['ask_question']('كيف اطبخ الرز'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages[-1]['type'],'fallback')
        self.assertEqual(self.st.inputs[0].get('max_chars'),1000)
    def test_primary_portals_only(self):
        from src.university_links import SERVICES
        expected={v['url'] for v in SERVICES.values()}
        for lang in ('ar','en'):
            self.st.session_state.tibyan_language=lang; self.render()
            self.assertEqual(set(u for _,u in self.st.links),expected)
            self.st.click('quick_register'); self.render()
            self.assertEqual(set(u for _,u in self.st.links),expected)
            self.assertNotIn('https://bu.edu.sa/', [line.rsplit(' ',1)[-1] for line in self.st.downloads[0]['data'].decode('utf-8-sig').splitlines()])
            self.st.click('nav_home'); self.render()
    def test_cancel_reset_preserves_messages(self):
        self.st.click('quick_register'); self.render()
        before=list(self.st.session_state.tibyan_messages)
        self.st.click('new_chat'); self.render()
        self.st.click('cancel_reset'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages,before)
        self.assertNotIn('confirm_reset_action',self.st.buttons)
    def test_directory_search_empty_results(self):
        self.st.click('open_directory'); self.render()
        self.st.session_state.service_search='zzzzzzz'; self.render()
        self.assertFalse(any(k.startswith('side_') for k in self.st.buttons))
        self.assertTrue(any('لا توجد نتائج' in c for c in self.st.content))
        self.st.session_state.service_search=''; self.render()
        self.assertIn('topic_8', self.st.buttons)
    def test_directory_preserves_chat(self):
        self.st.click('quick_register'); self.render()
        before=list(self.st.session_state.tibyan_messages)
        self.st.click('nav_services'); self.render()
        self.assertIn('topic_1',self.st.buttons)
        self.st.click('nav_chat'); self.render()
        self.assertEqual(self.st.session_state.tibyan_messages,before)

    def test_academic_tools_all_modes(self):
        self.st.click('open_tools'); self.render()
        self.assertIn('المعدل المحسوب: 4.00 / 4', self.st.content)
        self.st.session_state.gpa_scale=5; self.render()
        self.assertIn('المعدل المحسوب: 5.00 / 5', self.st.content)
        self.st.session_state.gpa_mode='cumulative'; self.render()
        self.assertIn('المعدل المحسوب: 4.12 / 5', self.st.content)
        self.st.session_state.academic_tool='absence'; self.st.session_state.absence_weekly=2; self.st.session_state.absence_weeks=20; self.st.session_state.absence_u_count=10; self.render()
        self.assertIn('غياب دون عذر: 25.00%',self.st.content)
        self.st.session_state.absence_u_count=41; self.render()
        self.assertTrue(any('لا يمكن أن يتجاوز' in c for c in self.st.content))
        self.st.session_state.academic_tool='calendar'; self.render()
        self.assertTrue(any('غير رسمي' in c for c in self.st.content))
        self.st.session_state.tibyan_language='en'; self.render()
        self.assertTrue(any('Indicative stipend date' in c for c in self.st.content))
