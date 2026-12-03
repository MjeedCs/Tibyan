"""Validate the canonical V14 JSON knowledge base and refresh service destinations."""
import json
from pathlib import Path
from src.university_links import links_for
ROOT=Path(__file__).resolve().parent
path=ROOT/'data'/'intents.json'
rows=json.loads(path.read_text(encoding='utf-8'))
refs=json.loads((ROOT/'data'/'references.json').read_text(encoding='utf-8'))
assert len({i['intent_id'] for i in rows})==len(rows)
for i in rows:
    assert all(r in refs for r in i['reference_ids'])
    i['source']=links_for(i['intent_id'],i['topic_id'])[0]['url']
path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(len(rows),'validated intents')
