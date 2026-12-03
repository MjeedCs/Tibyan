# Tibyan V10 — UI/UX release review (2026-12-03)

## V10 test scope
- 37 unittest methods passed. The UI-flow tests simulate Streamlit callbacks and session state: directory navigation, bilingual shortcuts and search, zero search results, chat retention, cancel/confirm reset, export, clarification and fallback, and primary portal URLs only.
- Python compilation and CSS top-level parsing passed. No live browser render or live portal availability test was performed for V10; Streamlit is not installed in the review environment.
- The V9 logo, all 34 bilingual intents, eight topics, matcher, datasets and frozen evaluation outputs are byte-for-byte unchanged. Only UI, removal of the alternate link, related tests and documentation are updated. The report and presentation prepared earlier describe V9.
- Primary destinations: https://lms.bu.edu.sa/ ; https://banner.bu.edu.sa/ ; https://portal.bu.edu.sa/ar/home . The alternate homepage is not displayed or returned in V10. Historical source notes are retained for transparency. Previous checks reached Blackboard but could not confirm the other two services live.

## Local acceptance checklist
1. Install requirements and run `python -m streamlit run app.py`.
2. Check the light landing page, directory, mobile layout, keyboard focus, Arabic and English and conversation rendering in the actual browser.
3. Open the three primary portal links on your network. The app does not test their live availability or access student accounts.
4. Try all quick questions, directory search, category selection, clarification, chat export, and cancel/confirm reset. Verify returning from the directory retains messages.
5. Run `python -m unittest discover -s tests -v` and review `results/release_test_log.txt`.

## Historical review (V9)
### Tibyan V9 — Release QA (2026-11-30)

## Test scope and outcome
- 34 automated unittest methods passed (21 original + 6 release regressions + 7 UI-flow simulations).
- Covers 8 topics, 34 bilingual intents / 68 answer variants, existing 40 illustrative utterances, normalization, fallback, contextual follow-ups, navigation aliases, valid HTTPS university-domain links, all quick actions in both interface languages, all eight category panels, directory search, conversation retention/reset, transcript export, and empty/long/noisy input.
- Python compilation passed. The FAQ builder reproduces the stored knowledge base. Original baseline matcher, original test set, diagnostic set and saved evaluation results are byte-for-byte unchanged from V8.2. Tests here are development regression checks, not an independent accuracy estimate.
- The UI-flow tests execute the actual app Python code with a small Streamlit test double. They verify callbacks and session transitions, not Streamlit's real rendering, network, browser widget internals or accessibility behavior. A live Streamlit browser test remains necessary: installation failed because no package distribution was available in this environment.
- Visual inspection: the PNG was rendered directly from the new editable SVG; one five-point faceted star, no overlaid university emblem, no robot or generic four-point sparkle. Colors are university-inspired, not official specifications. This is original vector construction; a complete global trademark/similarity clearance has not been performed.

## External portals
- Blackboard https://lms.bu.edu.sa/ — login page returned during web check.
- University portal https://portal.bu.edu.sa/ar/home — not reachable from verification tool; official guides cite this address. Alternative https://bu.edu.sa/ also timed out; both are retained as explicitly labeled routes, not guaranteed working endpoints.
- Banner https://banner.bu.edu.sa/ — web verification timed out. The university advising guide documents this domain. No account sign-in attempted. These checks do not establish that the services are down for students in Saudi Arabia.

## Remaining acceptance checks on a machine with Streamlit
1. Install requirements and run `python -m streamlit run app.py`.
2. Inspect landing page, sidebar and chat at desktop and mobile widths; switch Arabic/English and check text wrapping and keyboard focus.
3. Open Blackboard, Banner and university portal from your own network; try the alternative university link if needed.
4. Try each category, ask a free-text question, choose a clarification, download transcript, return Home then reopen chat, and reset.
5. Review academic guidance with the instructor. Dates, policies and personal account details are not live data. The rule-based assistant may misinterpret unfamiliar paraphrases and questions with multiple requests; ask one academic question at a time.

## Reproduction
```sh
python -m unittest discover -s tests -v
python -m compileall -q app.py src tests
```
