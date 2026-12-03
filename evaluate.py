"""Evaluate topic selection and out-of-scope fallback, not answer factuality."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from src.matcher import TibyanMatcher

ROOT = Path(__file__).resolve().parent


def error_type(expected, result):
    if expected == result['topic_id']:
        return ''
    if expected is None:
        return 'false_positive'
    if result['topic_id'] is not None:
        return 'wrong_topic'
    if result['reason'] == 'ambiguous':
        return 'ambiguous_fallback'
    return 'missed_keyword'


def evaluate(data_path, prefix):
    cases = json.loads(data_path.read_text(encoding='utf-8'))
    matcher = TibyanMatcher()
    rows = []
    summary = {'dataset': data_path.name, 'questions': len(cases), 'methods': {}}
    for method in ('baseline', 'match'):
        name = 'baseline' if method == 'baseline' else 'tibyan'
        counts = Counter()
        for case in cases:
            result = getattr(matcher, method)(case['question'])
            expected = case['expected_topic_id']
            error = error_type(expected, result)
            counts[error or 'correct'] += 1
            rows.append({'method': name, 'id':case['id'], 'question':case['question'], 'language':case['lang'], 'expected_topic_id':expected, 'predicted_topic_id':result['topic_id'], 'correct':not error, 'error_type':error, 'reason':result['reason'], 'score':result['score'], 'matched_keywords':'; '.join(result['matched_keywords']), 'answer':result['answer']})
        summary['methods'][name] = {'correct': counts['correct'], 'accuracy': round(counts['correct']/len(cases),4), 'errors': len(cases)-counts['correct'], 'error_types': {k:v for k,v in counts.items() if k!='correct'}}
    output = ROOT/'results'; output.mkdir(exist_ok=True)
    (output/f'{prefix}_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    for suffix, selection in [('predictions', rows), ('errors', sorted((r for r in rows if not r['correct']), key=lambda r:(r['error_type'],r['method'],r['id'])))]:
        with (output/f'{prefix}_{suffix}.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(selection)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--diagnostic',action='store_true',help='Use separate stress cases, not the primary test set')
    args=parser.parse_args()
    if args.diagnostic:
        evaluate(ROOT/'data'/'diagnostic_set.json','diagnostic')
    else:
        evaluate(ROOT/'data'/'test_set.json','test')
