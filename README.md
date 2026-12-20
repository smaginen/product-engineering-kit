# Product Engineering Kit

[Русский](README.ru.md) · [Product Knowledge](#product-knowledge) · [Codex skill](.agents/skills/pek/SKILL.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

Return to a product initiative after two weeks away. Can you tell what changed, which requirement still applies, where the evidence is, and what to do next?

Product Engineering Kit (PEK) is a local proof of concept for that task. It combines a Codex skill, a small Python tool, and a dashboard you can open in a browser. The demo follows one fictional initiative to keep a trader’s available limit up to date after a trade changes status.

## Try the demo in two minutes

```sh
git clone https://github.com/smaginen/product-engineering-kit.git
cd product-engineering-kit
```

1. Open [dashboard.html](dashboard.html) from your local copy in a browser. You can explore it without installing anything. The demo interface and sample documents are in Russian.
2. Select **До встречи** (Before the meeting) and look at the approved requirement. Then select **После встречи** (After the meeting).
3. Click the **1 мин** row to read the meeting transcript. Open **Real-Time** to check the Jira excerpt. Did the meeting change the requirement?
4. Check **Needs Review** for the next action. Use **Обратная связь** (Feedback) to download a note you can share manually.

The team proposed a one-minute interval to reduce load. The Product Owner kept the existing requirement pending measurements. The next step is to agree on a measurable delay from a trade status change to the updated limit.

![The fictional Limit Utilization dashboard with five sources and two open questions](docs/dashboard.png)

## Product Knowledge

Product Knowledge is the part of PEK that connects claims about the product to their sources. Each entry has a status and an exact quote. The dashboard keeps proposals visible alongside approved requirements and shows where the evidence is incomplete.

| View | Question | Example evidence |
| --- | --- | --- |
| AS-DOCUMENTED | What does the documentation say? | Confluence says every 5 minutes. |
| AS-IMPLEMENTED | What does the code specify? | The scheduler on the main branch runs every 10 minutes. |
| AS-OBSERVED | What did we measure? | Completions were 15 minutes apart during a 45-minute window. |
| AS-IS | What behavior have we verified? | Still open. The deployment and actual start times need checking. |
| TO-BE | What has been approved? | Jira calls for Real-Time updates when a trade changes status. |
| PROPOSED | What is under discussion? | The meeting transcript suggests a one-minute interval. |

The schedule describes when a job should start. The metric records when it finished. Comparing those numbers alone cannot tell you how long a trader saw an outdated limit.

## Add a meeting

Open the project root in Codex with Python 3.9 or newer available. No extra Python packages are required. Use a disposable copy for experiments. Create `team/inbox/follow-up.md` with a fictional update like this one.

> Engineering suggested refreshing every 30 seconds. The Product Owner deferred a decision until the load test.

Send this message in Codex.

```text
$pek sync
```

Refresh the dashboard. Look for a new Draft linked to the follow-up, with the approved requirement preserved. The before/after switch belongs to the bundled demo and disappears when you add your own data. Run sync again to check that the same note is counted once.

In a new chat, send `$pek status` for the goal, the latest change, the remaining questions and the next step. If Codex does not discover the skill, ask it to follow [.agents/skills/pek/SKILL.md](.agents/skills/pek/SKILL.md) from the project root.

## Five ways to use PEK

Use these as messages in Codex. Only `$pek status` and `$pek sync` are skill commands. The rest are ordinary questions about the available evidence.

| Situation | Try this in chat | What to check |
| --- | --- | --- |
| Returning after two weeks | `$pek status — What changed, what is still approved, and what should I do first? Cite each source.` | The one-minute proposal is visible alongside the Real-Time target. |
| Preparing for a Product Owner discussion | `Which decision is blocking acceptance? Give me one question to ask and show the Jira wording.` | Agree on the maximum elapsed time from the status change to a visible limit update. |
| Investigating a delay | `Compare the documentation, scheduler and production measurements. What would distinguish a late start from a slow job?` | Ask for the deployed version, scheduled and actual start times, and finish times for the same runs. |
| Preparing QA | `Draft Given/When/Then tests for a Trade status change. Mark any missing acceptance threshold explicitly.` | A proposed interval should never silently become a pass criterion. |
| Recording a decision | `$pek sync — Compare the new decision note with the earlier proposal. Which review questions remain open?` | Append a new source first. A decision about the target cannot prove that the code was deployed. |

## How sync works

Codex reads new Markdown and text sources, extracts claims, and updates [the initiative](team/initiative.json). The Python helper checks that each quote occurs exactly once in its source, records line numbers, validates review references, and builds the dashboard. It checks previously indexed files against [saved checksums](team/sources.json). Add corrections as new files so existing citations stay verifiable.

You can run these commands directly to inspect the prepared data or rebuild the page. Free-text analysis requires the Codex skill.

```sh
python3 pek.py status
python3 pek.py sync
```

## Privacy and scope

This prototype models one Team Space on one computer. It has no shared login, server, background sync, or live Jira and GitLab connections. The provided records are synthetic.

The `personal/` folder is excluded from Git and outside the sync workflow. This convention does not enforce operating-system permissions. Team files and the generated dashboard contain source material. Keep real project data in a separate private workspace. Never push transcripts, generated quotes, or internal project details to a public repository.

## Start a separate pilot

Keep the public clone as a demo. For each new initiative, open an empty private folder outside any public Git repository. Copy only `pek.py`, `template.html` and the `.agents/skills/pek/` directory into it, preserving their paths. Create `team/inbox/` and save the following [starter file](docs/empty-initiative.json) as `team/initiative.json`, replacing the title and goal.

```json
{"title":"Order confirmation","goal":"Reduce the time until a buyer sees confirmation.","demo":false,"facts":[],"reviews":[]}
```

Start with a short, sanitized requirement and a meeting note in separate UTF-8 `.md` or `.txt` files. Run `$pek sync` in Codex. The first sync generates the dashboard and the source checksums. Existing demo files and checksums belong to the sample only.

## Community

[Report an issue](https://github.com/smaginen/product-engineering-kit/issues/new/choose) with a fictional reproduction. Read the [contribution guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md). Report vulnerabilities [privately](SECURITY.md). Released under the [MIT license](LICENSE).
