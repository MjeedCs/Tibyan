import re
import unicodedata


def clean_arabic_text(text: str) -> str:
    # Remove Arabic vowel marks and tatweel, then normalize letter variants.
    text = re.sub(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]', '', text)
    return text.translate(str.maketrans('إأآٱةىؤئ', 'ااااهيوي'))


def preprocess_text(text: str) -> str:
    text = unicodedata.normalize('NFKC', text or '').lower()
    text = clean_arabic_text(text)
    text = re.sub(r'[^\w\s]|_', ' ', text)
    return ' '.join(text.split())
