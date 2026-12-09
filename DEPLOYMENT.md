# Deployment and stability checks

This is an interface refresh of the approved academic release. The NLP engine, answer data, attendance and GPA calculations, and frozen evaluation files are unchanged. The user-facing version label is removed. The new vector mark is an independent open-book/dialogue identity, not an official university logo.

Changes: direct allowlisted HTML anchors replace repeated service link widgets; chat submission uses a stable widget key and callback without an explicit second rerun; transcript download does not rerun the app; sidebar opens automatically according to viewport; the Streamlit dependency is fixed to a documented release (1.55.0). The dependency could not be installed in the editing environment, so real browser compatibility and Cloud behavior require validation on the deployment.

## Update the existing repository (keep its `.git` folder)

1. Back up the local repository and extract the supplied update archive. Copy the update files into the existing project folder, overwriting only the matching files. Do not delete `.git`.
2. Run `python -m pip install -r requirements.txt` and `python -m unittest discover -s tests -v`. Then run `python -m streamlit run app.py`.
3. Stop Streamlit and review `git status`. Commit the changed files and push to the existing `main` branch. The existing app URL need not change.
4. In Community Cloud, verify the app is public. Review Cloud logs for errors; use Reboot if necessary after the update. Do not disable CORS or XSRF protections. Verify the installed Streamlit version in the build log.
5. Test in an incognito browser and on Android/iOS using Wi-Fi and mobile data. Test home → chat → services → tools → chat; repeat an answer containing the same university link, switch language, send a question, and open a portal. Test with two independent browsers and after reconnecting. Save screenshots and logs for failures. No live Cloud test is claimed by this package.

Community Cloud may sleep after 12 hours of inactivity. If the link remains unreachable for some people, capture the exact browser message and Cloud logs; test without an in-app browser or VPN. If the site opens but all native controls stop, inspect the browser network/WebSocket connection. Before the university presentation, keep a local backup running on the presentation computer.

Official documentation: https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app and https://docs.streamlit.io/knowledge-base/deploy/remote-start
