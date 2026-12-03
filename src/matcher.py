import json
import re
from pathlib import Path
from src.cleaner import preprocess_text

DEFAULT_KB = Path(__file__).resolve().parents[1] / 'data' / 'kb.json'
FALLBACK = {
    'ar': 'عذراً، لم أجد إجابة مناسبة. أعد صياغة سؤالك أو اسأل عن إحدى الخدمات الأكاديمية المدعومة.',
    'en': 'Sorry, I could not find a suitable answer. Please rephrase your question or ask about a supported academic service.'
}


def detect_language(text):
    ar = len(re.findall(r'[\u0621-\u063a\u0641-\u064a]+', preprocess_text(text)))
    en = len(re.findall(r'[A-Za-z]+', text))
    return 'ar' if ar >= en else 'en'


def contains_phrase(tokens, phrase):
    n = len(phrase)
    return n > 0 and any(tokens[i:i+n] == phrase for i in range(len(tokens)-n+1))


class TibyanMatcher:
    def __init__(self, kb_path=DEFAULT_KB, threshold=1):
        self.threshold = threshold
        self.knowledge_base = json.loads(Path(kb_path).read_text(encoding='utf-8'))
        self.compiled = []
        for topic in self.knowledge_base:
            raw = topic['keywords_ar'] + topic['keywords_en']
            normalized = {tuple(preprocess_text(k).split()) for k in raw}
            self.compiled.append((topic, normalized))

    def _result(self, query, topic, score, reason, matched=()):
        lang = detect_language(query)
        return {'success': topic is not None,
                'topic_id': topic['topic_id'] if topic else None,
                'topic': topic['topic_name_'+lang] if topic else None,
                'answer': topic['answer_'+lang] if topic else FALLBACK[lang],
                'score': score, 'reason': reason, 'matched_keywords': list(matched), 'language': lang}

    def match(self, user_query):
        tokens = tuple(preprocess_text(user_query).split())
        candidates = []
        for topic, keywords in self.compiled:
            hits = sorted(k for k in keywords if contains_phrase(tokens, k))
            # A matching multi-word phrase is more specific than a single word.
            # Do not count shorter keywords already covered by a longer match.
            hits = [k for k in hits if not any(len(other)>len(k) and contains_phrase(other,k) for other in hits)]
            score = sum(len(k) for k in hits)
            if score:
                candidates.append((score, topic, hits))
        if not candidates:
            return self._result(user_query, None, 0, 'no_keyword')
        candidates.sort(key=lambda x: x[0], reverse=True)
        score, topic, hits = candidates[0]
        if score < self.threshold:
            return self._result(user_query, None, score, 'below_threshold')
        if len(candidates)>1 and candidates[1][0] == score:
            return self._result(user_query, None, score, 'ambiguous')
        return self._result(user_query, topic, score, 'matched', (' '.join(k) for k in hits))

    def baseline(self, user_query):
        # Exact, case-sensitive keyword/phrase match; no preprocessing.
        tokens = tuple(user_query.split())
        scores = []
        for topic in self.knowledge_base:
            keywords = {tuple(k.split()) for k in topic['keywords_ar']+topic['keywords_en']}
            hits = [k for k in keywords if contains_phrase(tokens,k)]
            if hits:
                scores.append((len(hits),topic))
        scores.sort(key=lambda x:x[0], reverse=True)
        if not scores:
            return self._result(user_query,None,0,'no_keyword')
        score,topic=scores[0]
        if len(scores)>1 and scores[1][0]==score:
            return self._result(user_query,None,score,'ambiguous')
        return self._result(user_query,topic,score,'matched')
