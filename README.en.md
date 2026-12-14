[简体中文](README.md) · **English**

# AI SDLC

### From vibe coding to sustainable software engineering

**Your prototype works. Two weeks later, can a fresh Codex chat pick up version two?**

AI SDLC is a Codex skill for solo developers. You decide what to build and which risks to accept. A lead agent breaks the work into tasks, coordinates implementation and review, and keeps requirements, design decisions, and evidence in the project. The next session can see what changed, what still holds, and what needs checking.

[Try it](#try) · [Install](#install) · [Architecture](docs/ARCHITECTURE.md) · [Technical spec](docs/SPEC.md) · [Validation](docs/VALIDATION.md)

![A solo developer leads an AI team across product, architecture and engineering to deliver verifiable, maintainable software](docs/assets/concept-en.svg)

## Eight scenarios passed. Independent review still found two defects.

We used the workflow to test its own recovery logic. After the first eight checks passed, another agent tried two inputs we had missed.

- **What if both request IDs are missing?** Two empty values could match and trigger an action that should have stayed on hold.
- **What if one order has two requests?** The recovery logic expected a single recorded intent and failed when it found a second one.

The original agent fixed both defects. An independent reviewer reran the expanded suite. **All 18 offline scenarios passed** under the assumption of sequential writes and a complete event log. [See the evidence and limits](docs/VALIDATION.md).

<a id="try"></a>
## Try it on one small task

Clone the repository, open it in Codex, and try this read-only prompt. No installation is needed for this example.

```text
Read skills/ai-sdlc/SKILL.md and only the references relevant to this task.
Check examples/orders without editing it. Select Paid (已支付), go to page two,
and return. Verify the active filter, visible orders, and total.
Report what you observed and mark anything you couldn't verify.
```

You can also open the [Chinese-language order list](examples/orders/index.html) locally. Paid orders 01 and 03 appear on page one, order 05 appears on page two, and the total stays at three.

Already installed? Start with a product decision.

```text
$ai-sdlc I'm considering an AI button that retries failed exports in bulk.
Of the last eight support requests, six were about expired download links
and two jobs were still running. Challenge the idea and propose the smallest
useful experiment. Don't write code yet.
```

## Who decides what?

![One developer coordinates two workstreams, independent review, and verified delivery through a lead agent](docs/assets/workflow-en.svg)

| When | You | The workflow |
|---|---|---|
| Exploring a product | Describe the user and the problem | Look for contrary evidence and cheaper alternatives |
| Choosing a design | Weigh major trade-offs | Compare options and test risky assumptions |
| Starting development | Authorize the scope | Assign owners, agree on interfaces, build a working path |
| A check fails | Revisit commitments if they need to change | Reproduce, repair, and verify the affected behavior |
| Starting a new session | Open the project and ask to continue | Reconcile plans with code, evidence, and outstanding actions |

Routine engineering decisions stay with the agents. Changes to product commitments, new permissions, major costs, and irreversible operations need your approval. Creating or messaging independent chats also requires the appropriate authorization and host support.

### What a handoff looks like

In a controlled run we deliberately seeded a pagination defect. The lead agent checked one result while the other agent was still working.

| Elapsed | Action |
|---|---|
| 0–1 s | Agent A started the query logic. Agent B started the page. They shared a contract for filtering and totals. |
| 24 s | A returned its first version. The lead reproduced unpaid orders appearing on page two. |
| 38 s | The lead sent the failing input back to A in its original chat. B continued working. |
| 76–90 s | A returned the fix, then B delivered the page. The lead checked the integrated result in a browser. |

This timeline describes one run. [See how the lead coordinates implementation, review, and recovery](docs/ARCHITECTURE.md).

## What you keep for version two

A full project retains the outputs below. Existing equivalent documents can be updated in place. A small, isolated fix can start with reproducing the defect.

| Stage | Deliverable |
| --- | --- |
| S1 · Discover | Evidence for the user problem, assumptions, and reasons to reconsider |
| S2 · Define | A user-approved product brief with requirements, failure behavior, and acceptance criteria |
| S3 · Review | A standalone architecture document, a separate technical spec, an acceptance baseline, and an implementation plan |
| S4 · Build | Working code, a runnable verification entry point, and implementation evidence tied to the version |
| S5 · Accept and reflect | Acceptance results, a usable release, and a delivery record covering recovery and remaining gaps |

[Workflow specification](docs/SPEC.md) · [Product discovery](ai-guides/ai-pm-distillation.md) · [Agent design](ai-guides/agent-product-core-thinking.md) · [Architecture](ai-guides/architect-distillation.md) · [Engineering](ai-guides/engineering-rules.md) · [Collaboration](ai-guides/engineering-collaboration.md)

## A new chat caught a stale handoff note

A simulated service had recorded an order, but the response was lost. The handoff note said the request had never been sent. The new chat received the project location and permission boundaries, without the order status or repair steps. It checked the original request. It never submitted a second one.

| Pending after one lookup | Confirmed after a second lookup and duplicate notifications |
|:---:|:---:|
| ![One write and no fulfillment](docs/evidence/pending.png) | ![One write and one fulfillment](docs/evidence/confirmed.png) |
| 1 write · 0 fulfillments · 2 lookups left | 1 write · 1 fulfillment · 1 lookup left |

Screenshots show the scenario replayed in offline Chrome with a simulated service. The trial did not cover production payments, concurrent writes, or restarting the Codex app.

## Is it always faster?

**The evidence doesn't support that claim.** The v0.1 trial compared three workflows, with a single run per task and workflow. All three passed the same four browser scenarios. The candidate finished the order fix fastest but took longer than the native baseline on handoff analysis. Initial cache hits also differed.

The current **v0.2** adds required stage outputs and acceptance criteria. We reviewed these rules against missing documents, stale evidence, and conflicting requirements. Historical timings do not measure v0.2.

[Validation report](docs/VALIDATION.md) · [Six measurements](docs/evidence/measurements.csv)

<a id="install"></a>
## Install in Codex

Use Git and a Codex environment that discovers skills under its user configuration directory. Install just [`ai-sdlc`](skills/ai-sdlc/SKILL.md) to start. Both examples stop if the destination exists.

<details>
<summary>Windows · PowerShell</summary>

```powershell
git clone https://github.com/K0848/ai-sdlc.git
if ($LASTEXITCODE -ne 0) { throw 'Clone failed. Check the destination.' }
Set-Location ai-sdlc
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $root 'skills/ai-sdlc'
if (Test-Path -LiteralPath $dest) { throw "Already installed at $dest. Compare versions first." }
New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
Copy-Item -LiteralPath './skills/ai-sdlc' -Destination $dest -Recurse -ErrorAction Stop
```

</details>

<details>
<summary>macOS / Linux · Shell</summary>

```sh
git clone https://github.com/K0848/ai-sdlc.git && cd ai-sdlc && (
  dest="${CODEX_HOME:-$HOME/.codex}/skills/ai-sdlc"
  mkdir -p "$(dirname "$dest")" && mkdir "$dest" && cp -R skills/ai-sdlc/. "$dest/"
)
```

</details>

Open your project and invoke `$ai-sdlc` explicitly. If your client cannot find it, ask Codex to read `skills/ai-sdlc/SKILL.md` from the clone. The skill doesn't select a model, change global rules, or start a background service.

<details>
<summary>Long-running projects, data access, and compatibility</summary>

Optionally copy the entire [`planning-with-files-zh`](skills/planning-with-files-zh/SKILL.md) folder into the same `skills/` directory, including its scripts and templates. The lead agent maintains project records under `.claude/`. Keep private records out of public commits.

Planning helpers require the relevant Python or shell environment. The optional `session-catchup.py` reads local session logs and should only be used with permission. Core usage requires no hooks. Permissions, isolation, and protection against duplicate writes depend on the host and the project. A late completion event must not restart paused work.

The legacy `ai-product-quality-loop` is retained for compatibility. New projects only need the current workflow.

</details>

## Design influences

We drew on [AWS AI-DLC](https://github.com/awslabs/aidlc-workflows) for task-specific workflows, [Anthropic's harness research](https://www.anthropic.com/research/harness-design-long-running-apps) for independent evaluation, and [gstack's public evaluations](https://github.com/garrytan/gstack-evals) for measuring which mechanisms earn their keep. The measurements here come from our own trials.

*The workflow instructions, supporting guides, and detailed reports are in Simplified Chinese.*
