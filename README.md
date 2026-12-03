# Tibyan | تبيان

**CS1763 – Natural Language Processing | Topic A8 – Rule-Based Chatbot**

A bilingual educational student assistant. It selects a topic from a local JSON knowledge base and returns its Arabic or English answer. No external AI model or API is used at runtime. The answers are illustrative, not official university policy.

## Setup (Windows / PyCharm terminal)

Open the `tibyan_project` folder, then run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).
Python 3.10+ is recommended. The matcher and evaluation need only the standard library. The UI needs Streamlit.

## Project structure

```text
tibyan_project/
  app.py                  Streamlit chat interface
  build_kb.py             Rebuild the bilingual knowledge base
  requirements.txt        UI dependency
  src/
    cleaner.py            Text normalization
    matcher.py            Baseline and improved rule-based matcher
  data/
    kb.json               Eight bilingual topics, keywords, answers
    test_set.json         Primary 20 labeled questions
    diagnostic_set.json   47 separate stress/diagnostic questions
  evaluate.py             Accuracy, predictions, error analysis
  results/                Actual generated JSON and CSV outputs
  tests/                  Core unit tests
  EVALUATION.md           Interpretation and limitations
```

## Method

1. Normalize Unicode, lowercase English, strip Arabic diacritics and tatweel, normalize Arabic letters, replace punctuation with spaces and collapse whitespace.
2. Match complete keywords or consecutive token phrases, including listed synonyms, rather than arbitrary substrings.
3. Score unique matches by their number of words, excluding shorter matches contained in a longer matched phrase. Pick the top topic when its score is at least 1 and it is not tied.
4. Use a fallback if no topic meets the rule or the top scores tie. Choose the response language from the dominant Arabic/Latin word count (Arabic on ties).

The baseline uses the same knowledge base but exact case-sensitive keyword/phrase matching on whitespace-separated tokens, without preprocessing. It counts matched phrases equally and rejects ties. Thus the comparison measures the combined effects of normalization and scoring; it does not isolate either effect alone.

## Examples

- كيف أضيف مادة؟
- How can I check my final grades?
- كيف أتواصل مع المرشد الأكاديمي؟
- I cannot access BLACKBOARD.
- What is the weather tomorrow? (fallback)

## Evaluation

The primary test contains 8 Arabic, 8 English and 4 out-of-scope questions. The saved results were generated from one primary evaluation run after the rules were implemented. Do not tune the rules using these results and then present a rerun as an independent test. For a fresh independent evaluation, have a team member write new questions without looking at the keywords. The separate diagnostic set intentionally stresses spelling, capitalization, punctuation, unsupported requests and paraphrases. Its results are not combined with primary accuracy.

```powershell
python -m unittest discover -s tests -v
python evaluate.py --diagnostic
# Run only when conducting the final evaluation on a frozen test set:
python evaluate.py
```

To rebuild the JSON after editing `build_kb.py`:

```powershell
python build_kb.py
```

## AI disclosure

ChatGPT assisted with extending the original four-topic implementation, refining the matcher, drafting additional sample questions and documentation, and running automated evaluation. The team should review the code, labels, answers and reported results, and declare the actual AI assistance in its submission. No official university records or external dataset were used. No claim of instructor approval is made here.

## v2.0: intent-aware assistant

The interactive app now uses `src/assistant.py`, with 34 bilingual intent rules in `data/intents.json` within the existing eight topics. `build_intents.py` is the editable source for the FAQ content. It uses normalized phrase rules, prioritizes longer phrases, and asks for clarification when intent is unclear. Some short follow-ups are supported using the previous topic. It provides steps and reference links, not live personal records or current dates. Update the authored FAQ content after checking official university instructions; links to the university home page are navigation pointers, not proof of every procedural suggestion.

The original `src/matcher.py`, primary test, diagnostic set and saved v1 results are unchanged for reproducibility. They evaluate topic matching only; do not present their scores as v2 intent accuracy. `tests/test_intents.py` contains development regression checks, including 40 illustrative queries, not a held-out evaluation. For a new evaluation, freeze the rules and have another team member independently label new queries by topic AND intent, including ambiguous and out-of-scope questions. Evaluate answer usefulness and factual accuracy separately.

The original proposal stated no external data: the v2 FAQ wording is authored rather than copied, but adds reference links and general university-oriented guidance. Declare AI assistance and external references; confirm the change with the instructor if the original scope must be maintained. No external web requests occur at runtime. See `SOURCES.md`.

## v3.0: Tibyan visual identity and interface

The UI now has an original Tibyan mark (an open book within a speech bubble), a welcoming dashboard, eight interactive service cards, four verified quick-action shortcuts, a searchable bilingual service directory, related questions, a bilingual interface switch, and local text transcript export. Selecting a service opens its actual FAQ intents; clicking a question returns the existing intent answer. Free text still uses the unchanged rule-based assistant. The welcome dashboard hides once a conversation begins. No external fonts, image downloads, or APIs are needed.

The palette is inspired by the university's colors, not claimed as an official brand specification: navy `#142D58`, sky blue `#37A9E0`, and leaf green `#8CC63F`. The project is independent and does not use the official university logo. Brand assets are in `assets/`; Streamlit colors are defined in `.streamlit/config.toml`.

To run from VS Code, open the extracted `tibyan_project` folder (where `app.py` is), and use the setup commands above. If a browser does not open automatically, open http://localhost:8501. Test the UI manually: switch Arabic/English, try each shortcut, explore a category, search for a service, ask a free-text question, choose a clarification, save the chat, and start a new conversation. Core and catalog tests can be run with `python -m unittest discover -s tests -v`. These tests do not constitute a live browser test. The current development environment lacks Streamlit, so visual/browser validation is pending. The existing evaluation files remain unchanged; this release changes presentation, not model performance.

AI disclosure update: ChatGPT also assisted with the original Tibyan graphic mark and the interface redesign.

## v4.1 — robot identity and direct university portals

- New original robot mark (`assets/tibyan-mark.svg` and `.png`), displayed in the sidebar, landing page, chat avatar and tab icon. Inspired by the university emblem, but clearly an independent course project.
- Three direct official-domain service buttons on the landing page and sidebar, with context-specific shortcuts in the assistant's answers and chat transcript.
- The link catalog and routing rules are centralized in `src/university_links.py`. The 34 bilingual intents and eight topics remain; explicit navigation requests (e.g. `رابط بنر`, `Blackboard link`) also work without a model or API. `build_intents.py` regenerates the updated JSON links.
- Blackboard sign-in page was reachable during web verification; Banner and university homepage URLs were documented but their live pages could not be fetched from the verification environment. See `SOURCES.md`. The project does not verify credentials or execute university transactions.
- Run `python -m unittest discover -s tests -v` to test matching, intent responses, brand assets and service link selection. These tests do not check live portal availability or render the Streamlit interface.

## V7 — Premium academic interface (historical release)

- Retains the V6 non-robot, question-and-answer visual identity inspired by the university's geometric palette.
- Refined home dashboard with geometric hero artwork, bilingual quick questions, eight vector-icon service cards, live counts of available topics and intents, and university portal shortcuts.
- Selecting a service displays its real questions above the cards; selected cards are visually highlighted. The chat, search, language switch, related questions, new-chat action and transcript download remain available.
- Improved spacing, keyboard focus, responsive styles and reduced-motion support. No additional dependencies, remote fonts, or APIs.
- The V6 navigation URLs, FAQ content, NLP engine and saved evaluation results are unchanged. The earlier note on unverified live Banner availability still applies.
- Validation: Python syntax check and all 21 existing unit tests pass. Streamlit is unavailable in the development environment; a live browser rendering and manual UI check are still required.

## V8 — Unified interface

The previous V7.1 mark is retained as a single, unframed image in the hero, sidebar and chat identity. The layered decorations and old CSS overrides have been replaced by one consistent stylesheet, with navy, sky blue and leaf green accents, a calm background, two-column service cards and improved chat styling. Home and Current conversation navigation preserve the ongoing session; New chat explicitly clears it. Student-entered text is rendered as plain text. All FAQ rules, portal URLs and evaluation data are unchanged. No extra dependencies were added. Live browser validation is pending because Streamlit could not be installed in the development environment. AI assistance: ChatGPT contributed to the UI redesign and verification.

## V9 — Reviewed release (historical)

A custom five-point, three-facet star replaces the layered emblem. SVG and PNG use identical geometry. The visual identity is inspired by the university palette, not an official logo or a trademark clearance. CSS now uses one baseline with responsive adjustments, rather than conflicting release overlays. The assistant supports additional common navigation phrases, retains all 34 bilingual intents, and includes the university homepage as an alternative to its portal. The external services may be unavailable independently of Tibyan. The original topic evaluation is preserved; regression tests do not constitute independent accuracy evaluation.

Run `python -m unittest discover -s tests -v` before submission. See `QA_REPORT.md` for actual test scope and remaining browser/portal checks.

## V10 — Conversation-first UI/UX (historical)

A compact light welcome area, four quick questions, and an independent service-directory page reduce homepage clutter. The three primary portals (Blackboard, Banner and university portal) are the only navigation destinations. The alternative university link was removed from the app, catalog and regression tests. Search is available in the directory in Arabic and English; the sidebar prioritizes navigation. New chat requires confirmation when messages exist. The existing star identity, 34 bilingual intents, eight topics, and frozen academic evaluation are retained. The original report and presentation describe V9, not this UI revision. See QA_REPORT.md for testing limits. AI assistance: ChatGPT contributed to the UI/UX update and regression tests.

## V11 — Academic Intelligence Edition (historical V11, 2026-12-03)

- 80 bilingual intents (160 authored answer variants), eight topics. Each answer has a review date and evidence classification: published source, unofficial estimate, or practical guidance. The three primary navigation portals are unchanged. Evidence-document links are shown separately, not alternate university portals.
- The published BU 1444 AH rules provide credit loads, absence thresholds, appeals, GPA and honors. These are versioned, not a guarantee that no later amendments exist. Training hours are explicitly restricted to the program documented in the source.
- The 27th stipend date and selected 1448 AH calendar entries are indicative, not official announcements. The stipend estimate is computed with Saudi local date; no holiday adjustments or bank status are inferred. A conflicting second-term start date was omitted. General stipend amounts are secondary reporting, not verified net payments at BU.
- Academic tools: term and projected cumulative GPA (4/5 scales), unexcused/excused absence hours, calendar and stipend estimate. Tools are available from the sidebar, home page and relevant answers. All calculation is local. No private records or API credentials required.
- `data/intents.json` is now the editable canonical answer file. `data/references.json` contains the source catalog. `python build_intents.py` validates IDs and refreshes the service destinations without overwriting the answer content. `src/academic_tools.py` contains the calculators and the versioned calendar snapshot. `python -m unittest discover -s tests -v` runs regression and UI-flow simulations.
- The original evaluation, topic matcher, datasets and brand files are unchanged. The V11 regression checks are not an independent evaluation of the new intent classifier. Update the report and presentation to reflect V11 before submission. AI assistance: ChatGPT contributed to content research, implementation and testing; all source-based statements should be checked against any newer official regulations before deployment.

## V12 — 1448 AH source refresh (historical)
86 bilingual intents / 172 answer variants. The 20 original intents added or updated with Wamda references include registration, CRN, degree-plan audit, transfer, email, Blackboard, English placement, postgraduate registration, calendar and excellence stipend. Wamda is an independent volunteer channel, not an official university source. Its post links appear under evidence only; the three service portal destinations are unchanged. Past windows are explicitly past; no claim that a newer regulation supersedes the 1444 AH regulation is made. Calendar and transfer PDF attachments could not be inspected; detailed dates from Laamea remain unofficial and transfer thresholds are not asserted. See `V12_SOURCE_REVIEW.md`. No Telegram API or automatic syncing. Original experiment remains unchanged. UI tests use a simulated Streamlit runtime, not a browser.

## V13 — University-issued 1448 AH documents (historical)
102 bilingual intents, 204 authored answer variants, 31 calendar entries grouped from the two-page calendar. The supplied calendar replaces unofficial calendar dates. The transfer guide is specifically the July 2026 cycle; no claim of unchanged rules for the January or July 2027 application windows is made. Eight college categories covered; Applied College program-specific tables are referred to directly rather than generalized. The 4-point GPA thresholds are not converted automatically. Evidence includes the attachment repost and page number. Three primary service links and original evaluation remain unchanged. Stipend estimates and 1444 AH general rules are not superseded by these documents. UI flow is simulated; live browser and portal availability have not been verified. See V13_SOURCE_REVIEW.md.

## V14 — Direct answers and evidence review
102 bilingual intents retained. Financial amounts are general regulatory amounts, not verified live BU payroll. 2025 national cooperative-training policy added; individual CS hours remain unspecified. GPA defaults to four points; both scales supported. Source metadata is shown on demand rather than repeated as warnings. See V14_SOURCE_REVIEW.md.

## V15 — Wamda public-source expansion
119 bilingual intents (238 answer variants), 17 new intents and nine revised existing answers. Community sources remain distinct from official regulations; no interactive bot or private chat access. See V15_SOURCE_REVIEW.md and results/release_test_log.txt. 66 test methods passed. Frozen academic evaluation unchanged.

## V16 — targeted accuracy update
122 bilingual intents (244 answer variants). 72 test methods passed. See V16_ACCURACY_REVIEW.md. The runtime JSON is authoritative; historical build scripts are not a V16 rebuild procedure. Original topic evaluation unchanged.

## V17 — reliability and submission candidate
122 bilingual intents / 244 answer variants. 77 regression-test methods passed. The uncertain questions use conditional, actionable answers rather than invented facts. See `V17_READINESS.md` for the changes, evidence limitations, and submission checklist. Original frozen topic-level evaluation unchanged; this is not a claim of independent 95% accuracy. The runtime JSON remains authoritative.

## V18 — Student-facing clarity and lecture-based attendance
- The student UI and downloaded chat transcript no longer display reference attachments, source links or evidence panels. Only the three primary service destinations remain as navigation links; source records stay in `data/references.json`, answer metadata, and internal documentation for academic review and maintenance. No PDF files are bundled.
- The absence calculator accepts course credits, editable actual weekly contact hours, teaching weeks (15 as an editable example), weekly lecture count, and excused/unexcused missed lecture counts. Equal-length lectures are counted directly; mixed lecture/lab durations are weighted by contact hours. Scheduled lecture count is automatically calculated as weekly lectures × teaching weeks; the calculator assumes a regular weekly timetable. Credits are not assumed to be universally identical to contact hours.
- Warning/denial boundaries are unchanged from V17. Results are estimates, not official academic decisions. The original experiment and 122 bilingual intent IDs remain unchanged. Two absence answers were updated to explain the new calculator. All 85 regression and UI simulation tests passed, including rendering and transcript checks for all 244 answer variants. Browser rendering and live portal functions were not verified.

### V19 — Simplified attendance
Scheduled lecture totals are calculated automatically and displayed as results, not editable inputs. In mixed-duration mode, each weekly slot occurs once per entered teaching week.

### V20 — readable student experience
- Removes the old regulation year from all student-facing answers and titles while keeping accurate internal source metadata; this is a presentation change, not a claim of a newer regulation.
- Attendance outputs show the additional lectures before the shared 25% total absence limit, and the lecture that reaches the 20% unexcused warning or exceeds the total limit. Excused and unexcused absences are not separate allowances. Mixed-duration results apply individually to each weekly slot, not cumulatively. Results assume a regular timetable and do not determine an official denial decision.
- Removes the visible calculation formula and contact-hours calculation breakdown. Arabic and English chat answers direct users to the calculator rather than teaching the formula.
- Larger text throughout the interface: 18px base on desktop and 17px on small screens; chat text, controls, labels and cards have adjusted line heights and wrapping. Browser appearance has not been verified.

### V21 — separate absence thresholds
- One calculator for a single semester, with 15 teaching weeks as an editable default. The supplied 1448 calendar gives 83 teaching weekdays (17 full/partial teaching weeks) for semester 1 and 75 (15 weeks) for semester 2, before general final exams. Actual schedules can differ, including earlier general-preparation exams.
- Owner-confirmed thresholds: warning at 20% unexcused, denial at 25% unexcused or 50% combined, inclusive. This supersedes the previous calculator's shared 25% threshold for this project; the updated thresholds have not been independently verified against a current official university rule. Actual denial is determined by official attendance and accepted excuses.
- Separate remaining counts represent alternative scenarios, not additive allowances. Equal-duration and weighted mixed-duration lecture calculations use exact fractions. The chat answers use the same thresholds; no formulas or reference documents are shown to students.
- 101 tests pass, including exhaustive equal-duration counts for 1–40 scheduled lectures, boundary, mixed-duration and calendar tests, and bilingual UI simulations. Earlier tests asserting the superseded policy were updated. No actual browser validation.

### V22 — actual contact-hour schedule
- One semester calculator: actual lecture duration, weekly lecture count, teaching weeks (editable default 15), and accepted excused/unexcused missed lectures. Credit hours are no longer an attendance input. Mixed-length lectures have individual duration and missed counts.
- Optional exclusions for canceled, unreplaced meetings only if removed from the officially counted contact-hour total. Do not subtract the same cancellation twice via weeks and exclusions. Official denominator cannot be inferred from instructor absence alone.
- Owner-confirmed inclusive thresholds retained: 20% warning, 25% unexcused denial, 50% total denial. A 3-hour lecture over 16 weeks totals 48 hours: the fourth unexcused lecture reaches 25%; the eighth total absence reaches 50%. Safe-before-limit counts are 3 and 7, respectively, if no absences have occurred. Remaining counts are hypothetical, not actual future scheduled meetings.
- 107 passing tests, including bilingual UI simulation, schedule adjustments, mixed lengths and exact boundaries. No actual browser verification.
