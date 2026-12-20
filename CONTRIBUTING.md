# Contributing to Product Engineering Kit

Use English or Russian. Describe the decision you were trying to make and which part of the dashboard or Codex reply made it harder. Use fictional sources and remove personal information.

## Check a change

Use Python 3.9 or later. No third-party packages are required.

1. Run `python3 -m unittest discover -s tests -v`, then `python3 pek.py status` in a fresh clone. Expect five pieces of evidence, two open questions and an unconfirmed AS-IS.
2. Run `python3 pek.py sync` twice. With unchanged sample data the second run should leave the same files. Inspect `git diff` and explain any intentional changes.
3. Open `dashboard.html` locally. Compare the two meeting states. Open the meeting and Jira quotes. Verify that the one-minute suggestion stays a Draft and Real-Time stays Approved.
4. For a skill change, try the [follow-up meeting](README.md#add-a-meeting) in a disposable copy. Describe the outcome in your pull request.

Edit `template.html` to change the dashboard, then regenerate the demo. Check the staged diff for real source data, including content embedded in HTML and screenshots. Follow our [community guidelines](CODE_OF_CONDUCT.md). Submit only material you can share under the [MIT license](LICENSE).
