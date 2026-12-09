# Tibyan | تبيان

A bilingual rule-based academic assistant for Al-Baha University students. Independent academic project for CS1763 — Natural Language Processing (Topic A8). Not an official university service.

**Live app:** [tibyan-bu.streamlit.app](https://tibyan-bu.streamlit.app/)

## Features

- Arabic and English questions, 8 academic topics, 122 intents and 244 answer variants.
- Local JSON knowledge base, text normalization, rule-based matching, clarification and out-of-scope fallback.
- Searchable service directory and direct university links.
- GPA, contact-hour attendance and academic calendar tools. Attendance settings are estimates, not an official decision. The stipend date is indicative.
- No external generative AI model, API key or student-account access at runtime.

## Run locally

Open the project folder in VS Code and run with Python 3.11 or 3.12:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Tests and reproducibility

```powershell
python -m unittest discover -s tests -v
```

The frozen topic-level experiment is documented in `EVALUATION.md` and `results/`. It measures topic classification, not general factual accuracy. The knowledge base, academic tools and original evaluation data are unchanged by the interface refresh. See `SOURCES.md` for the source register and `DEPLOYMENT.md` for deployment and manual acceptance checks.

## Implementation

`app.py` is the interface; `src/` contains NLP and calculation logic; `data/` contains the editable knowledge base and frozen evaluation inputs; `assets/` contains the new independent dialogue/book mark and styles; `tests/` contains regression checks.

## AI assistance

ChatGPT (OpenAI) supported development, drafting, test generation and documentation. The deployed system itself uses local deterministic rules, not ChatGPT or a generative AI API.
