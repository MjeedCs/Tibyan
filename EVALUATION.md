# Evaluation and error analysis

## Primary results (20 questions)

| Method | Correct | Incorrect | Accuracy |
|---|---:|---:|---:|
| Exact keyword baseline | 7 | 13 | 35% |
| Tibyan | 20 | 0 | 100% |

Accuracy = (correct topic predictions + correct fallbacks) / number of questions.
The improvement on this small sample is 65 percentage points. This metric measures topic selection, not the factual accuracy or completeness of the answer text.

## Diagnostic results (47 separate questions)

| Method | Correct | Errors | Accuracy |
|---|---:|---:|---:|
| Baseline | 9 | 38 | 19.15% |
| Tibyan | 42 | 5 | 89.36% |

The stress set contains deliberately challenging variants, including many short keywords with diacritics, capitalization and punctuation. It is not a representative sample of ordinary student traffic. The two methods produced 43 erroneous predictions in total across the diagnostic set (not 43 distinct questions). Each actual error is listed and sorted in `results/diagnostic_errors.csv`; primary errors are in `results/test_errors.csv`.

| Diagnostic error category | Baseline | Tibyan |
|---|---:|---:|
| Missed keyword | 35 | 3 |
| False positive | 3 | 2 |

### Example failure modes

- Missed keyword: a paraphrase such as asking about monthly money can lack an explicit stipend keyword. This calls for more synonyms or better context handling in a future version.
- False positive: an unsupported request can contain a keyword that also occurs in a supported topic, such as a school project. Keyword rules cannot reliably determine the intended domain.
- Ambiguity: the matcher falls back when top scores tie. It does not yet ask a clarifying question or return multiple topic answers.

## Limitations and validity

- The primary test includes the three original cases and 17 newly authored examples. The same AI-assisted workflow produced the additions and the implementation, so this is not an independently collected blind benchmark. The reported 100% does not imply real-world 100% accuracy.
- The primary test was run once for the saved outputs; diagnostic tests are separate. A subsequent mixed-language UI unit test prompted a change from letter-count to word-count language detection. Topic predictions are unaffected; every evaluation question uses one script only. The proposal's requirement for at least 20 errors is addressed by reporting real diagnostic failures, mostly from the baseline. If the instructor requires 20 failures specifically from the improved method, the present results do not meet that interpretation; collect additional independent challenge cases rather than inventing failures.
- The original answers were revised to avoid unverified university-specific rules (for example, a fixed absence percentage). Answers are educational samples and require institutional verification before production use.
- Streamlit was not installed in the execution environment; the Python files were syntax-checked and core logic tested, but the browser UI was not run here. Verify it locally before submission.
