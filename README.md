# Product Engineering Kit

[Русский](README.ru.md) · [Product Knowledge](#product-knowledge) · [Codex skill](.agents/skills/pek/SKILL.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

Return to a product initiative after two weeks away. Can you tell what changed, which requirement still applies, where the evidence is, and what to do next?

Product Engineering Kit (PEK) is a local proof of concept for that task. It combines a Codex skill, a small Python tool, and a dashboard you can open in a browser. The demo follows one fictional initiative to keep a trader’s available limit up to date after a trade changes status.

## Start with one message

PEK has one Codex skill, `pek`. A small Python helper manages local files and builds the dashboard. Codex reads your sources and answers questions in chat.

1. [Download the ZIP](https://github.com/smaginen/product-engineering-kit/archive/refs/heads/main.zip) and extract it. Open the **whole folder containing `pek.py` and `AGENTS.md`** as a project in Codex. The skill is already inside `.agents/skills/pek/`.
2. With Python 3.9+ available, start a new chat and type **`$pek`**. You can also say “I’m working with Product Engineering Kit. Help me prepare for a meeting about delivery times.” No extra packages or separate skill installation are required.
3. Follow the Inbox link in the reply. In a fresh ZIP, the first start creates `workspace/team/inbox/` and `workspace/dashboard.html`. The top-level demo stays separate.
4. Add a UTF-8 `.md` or `.txt` note directly to the new Inbox. Tell Codex what you need in ordinary language. For example, “I have five minutes before the meeting. What do we know and what must we decide?”

PEK checks for new notes when you start or ask for meeting preparation. With no new notes it resumes the initiative. Ask for `$pek status` for a read-only summary, even with pending files. Nothing runs in the background. PDF and presentation files require a separate text extraction step.

## Try the demo in two minutes

```sh
git clone https://github.com/smaginen/product-engineering-kit.git
cd product-engineering-kit
```

1. Open [dashboard.html](dashboard.html) from your local copy in a browser. You can explore it without installing anything. The demo interface and sample documents are in Russian.
2. Select **Инициатива** (Initiative), then **До встречи** (Before the meeting) and look at the approved requirement. Then select **После встречи** (After the meeting).
3. Click the **1 мин** row to read the meeting transcript. Open **Real-Time** to check the Jira excerpt. Did the meeting change the requirement?
4. Check **Needs Review** for the next action. Use **Обратная связь** (Feedback) to download a note you can share manually.

The team proposed a one-minute interval to reduce load. The Product Owner kept the existing requirement pending measurements. The next step is to agree on a measurable delay from a trade status change to the updated limit.

![The fictional Limit Utilization dashboard with five sources and two open questions](docs/dashboard.png)

## Product Knowledge

**Карта продукта** (Product map) opens first. Select Trade, then follow its connections to Limit Engine and jobs/limits.py. Select an arrow to check the source of the relationship. Use the layer filters, search and zoom to focus on a process, domain entity, service or endpoint. Select **Диаграммы** (Diagrams) for state transitions, decision paths, components and message sequences.

The [text model](team/knowledge.json) holds nodes and directed links across Business, Domain, Architecture and Technical. Each points to evidence from the initiative. Ask Codex to build or update the map with `$pek sync`. A project with only older fact records stays readable. Ask Codex to map those facts to populate its first map.

### Diagram sources

- Edit [Mermaid text files](team/diagrams/) in the active `team/diagrams/` directory. Add a diagram record in `team/knowledge.json` to connect it to entities and supporting facts. The helper also picks up unregistered `.mmd`, `.mermaid` and fenced Mermaid blocks in Markdown files there.
- You can also put a standalone `.mmd` or `.mermaid` in the active Inbox. Markdown blocks in the Inbox appear once their source has been indexed. Add notes as new files to preserve citations.
- Run `$pek sync` and refresh the browser after editing. The browser builds the map and renders Mermaid from text. No SVG files are stored. Keep [vendor](vendor/) beside `pek.py` for offline rendering. The diagram viewer shows the source on errors. Keep diagrams under 50,000 characters, without links, external assets or configuration directives.

### Reading evidence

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

After starting PEK, create `workspace/team/inbox/follow-up.md` in your extracted copy. Use a fictional update like this one.

> Engineering suggested refreshing every 30 seconds. The Product Owner deferred a decision until the load test.

Send this message in Codex.

```text
$pek sync
```

Open `workspace/dashboard.html` and look for a Draft linked to the follow-up. Run sync again to check that the same note is counted once. Only the original demo has a before/after switch.

In a new chat, send `$pek status` for the goal, the latest change, the remaining questions and the next step. If Codex does not discover the skill, ask it to follow [.agents/skills/pek/SKILL.md](.agents/skills/pek/SKILL.md) from the project root.

## Five ways to use PEK

After starting PEK, use these as messages in Codex. The expected answers below illustrate the fictional Limit Utilization case. Your own answers depend on your project sources.

| Situation | Try this in chat | What to check |
| --- | --- | --- |
| Returning after two weeks | `$pek status — What changed, what is still approved, and what should I do first? Cite each source.` | The one-minute proposal is visible alongside the Real-Time target. |
| Preparing for a Product Owner discussion | `Which decision is blocking acceptance? Give me one question to ask and show the Jira wording.` | Agree on the maximum elapsed time from the status change to a visible limit update. |
| Investigating a delay | `Compare the documentation, scheduler and production measurements. What would distinguish a late start from a slow job?` | Ask for the deployed version, scheduled and actual start times, and finish times for the same runs. |
| Preparing QA | `Draft Given/When/Then tests for a Trade status change. Mark any missing acceptance threshold explicitly.` | A proposed interval should never silently become a pass criterion. |
| Recording a decision | `$pek sync — Compare the new decision note with the earlier proposal. Which review questions remain open?` | Append a new source first. A decision about the target cannot prove that the code was deployed. |

## How sync works

Codex reads new Markdown and text sources, extracts claims, and updates the active initiative JSON. The Python helper checks that each quote occurs exactly once in its source, records line numbers, validates review references, and builds the dashboard. It checks previously indexed files against saved checksums. Add corrections as new files so existing citations stay verifiable.

You can run these commands directly to inspect the prepared data or rebuild the page. Free-text analysis requires the Codex skill.

```sh
python3 pek.py init
python3 pek.py status
python3 pek.py sync
```

## Privacy and scope

This prototype models one Team Space on one computer. It has no shared login, server, background sync, or live Jira and GitLab connections. The provided records are synthetic.

The `personal/` folder is excluded from Git and outside the sync workflow. This convention does not enforce operating-system permissions. Team files and the generated dashboard contain source material. Keep real project data in a separate private workspace. Never push transcripts, generated quotes, or internal project details to a public repository.

## Working on another initiative

Use a fresh extraction per initiative. Repeating `$pek` or `$pek init` keeps existing work. The CLI prints the active data folder. Older standalone projects without demo data continue to use their existing `team/` and `dashboard.html`. Keep your working files when updating the kit. The generated dashboard contains quotes even if Git ignores their original files.

## Community

[Report an issue](https://github.com/smaginen/product-engineering-kit/issues/new/choose) with a fictional reproduction. Read the [contribution guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md). Report vulnerabilities [privately](SECURITY.md). Released under the [MIT license](LICENSE).
