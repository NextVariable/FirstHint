# FirstHint

**AI Market Intelligence & Opportunity Discovery Skill**

> Spot the signals. Discover the opportunities.

[简体中文](README.zh-CN.md) · [See a brief](docs/examples/host-research.md) · [Research cases](docs/README.md) · [How the Skill works](SKILL.md)

Ask a market question. FirstHint looks for recent changes, firsthand user experiences and competitive signals across relevant platforms. It links findings to dated originals and shows where the evidence runs out. Ask explicitly to turn a finding into a testable product opportunity.

Built for founders, product managers, product marketers, GTM teams, consultants and business researchers. Research is on demand. The default window is 30 days. Specify another range, language, market or set of sources in your question.

Formerly Vantage. Invoke the updated Skill with `$firsthint`. When upgrading, rename the Skill directory to `firsthint` and recreate any virtual environment there. The `vantage` CLI and `sourceglint` Python package remain supported.

> $firsthint What do Japanese users of AI meeting assistants still check manually? Search Japanese sources from the past 60 days. Include a workflow that went well.

### What a finding looks like

**Zero upload errors. Why did one album shrink from 620 to 493 photos?** A user found that some files had arrived without their album links. Check the original report and the follow-ups before deciding whether to rewrite the importer. [See the evidence and a same-question Codex comparison](docs/examples/host-research.md).

In a [recorded Japan study](docs/examples/beta-final-2026-11-24/demand.md), one author checked how numbers were interpreted against the recording or other materials. Another reported barely editing internal meeting notes. These accounts suggest a follow-up question about **which details people recheck**. Four retained records could not establish how common the problem was.

The Japan example is an edited summary of the November 2026 Beta run. [Read the account](https://note.com/m_aicreator04/n/n7eedb95d2d05) · [See the counterexample](https://note.com/shikigami_hr/n/n3ad70648994c)

| Question to try | What to look for |
| --- | --- |
| [Industry](docs/examples/beta-final-2026-11-24/industry.md) · What changed in coding agents? | Separate releases and previews from measured adoption. |
| [Competition](docs/examples/beta-final-2026-11-24/competition.md) · How did Cursor and Copilot change? | Compare the same dimensions. Leave missing firsthand feedback visible. |
| [Opportunity](docs/examples/beta-final-2026-11-24/opportunity.md) · Is a missing API field an unmet need? | Check the configuration first. Ask what would disprove the hypothesis. |

## Get started

**1. Install once in your terminal.** Skip this step if FirstHint is already installed.

```sh
git clone --depth 1 https://github.com/NextVariable/FirstHint.git ~/.codex/skills/firsthint
```

**2. Paste this into a new Codex chat.** Replace the question with your own. Everyday research uses Codex web access. No server, Python setup or extra API key is required.

```text
$firsthint Where did AI video creators have to redo work in the last 30 days? Find firsthand posts, workarounds and counterexamples.
```

- **Check a claim** — paste the sources and specify a cutoff. The Skill checks corrections, independent events and metric definitions within scope.
- **Investigate a topic** — the host searches relevant platforms, including local-language originals. Expect an answer grouped by finding, with dates, links, counterexamples and gaps. Request a platform breakdown if useful.
- **Explore opportunities** — ask for the user, obstacle, workaround and a test that could rule out the idea. Product or GTM advice is a separate opt-in.

## Optional connectors and evidence exports

Request a fresh JSONL ledger, specific connector or separate claim check when you need one. The Skill may also use a connector to close a specific evidence gap. The [interactive workflow](references/host-protocol.md) requires Python 3.10+, terminal access and a host that answers structured requests.

```sh
cd ~/.codex/skills/firsthint
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/firsthint doctor
```

On Windows use `.venv\Scripts\python.exe` and `.venv\Scripts\firsthint.exe`. Doctor checks local readiness. The [hybrid profile](config/sources-hybrid.yaml) offers GitHub, Reddit, Hacker News, YouTube, Qiita and host search. A configured route may be unavailable. Only report actual access. Host limits, language and sampling affect coverage.

For broader discovery with the optional bridge, use [the expanded profile](config/sources-expanded.yaml) with `--public-sources-only`. It offers 45 connector candidates plus host search within the existing query budget. See [public identifiers and limits](references/host-protocol.md). Metered source requests default to zero. [Source comparison with last30days](docs/last30days-5.md).

The `firsthint` CLI uses adaptive research with up to three rounds. The legacy `sourceglint` CLI and Python API retain single-pass defaults. See [worked requests](docs/examples/vantage-1.0.md). The statuses below apply only to pipeline results. Host-only briefs have no automatic ledger or independent semantic check.

<details>
<summary>How to interpret pipeline results</summary>


- `status`: `SUCCESS` means the required execution stages completed and a usable brief was produced; `PARTIAL` means usable output with a degraded stage; `NO_EVIDENCE` means no usable evidence; `FAILED` means the run did not complete. `SUCCESS` never implies full coverage or research quality.
- `delivery_level`: `full_brief`, `evidence_backed_brief`, `evidence_only_report` or `no_evidence`. It describes the deliverable, not the status.
- `research_quality`: a separate coverage verdict (`ADEQUATE`, `LIMITED` or `NOT_ASSESSED`). A brief cannot upgrade it.
- The JSON makes `execution_status` explicit while preserving the legacy `status`. Each factual finding carries an evidence support state: `supported` (the quote occurs verbatim in the cited item), `verified` (additionally passed the separate semantic check), `partial` (only part of the statement is quoted), `vendor_only` (only vendor material supports it) or `unverified` (support could not be established). A valid but unrelated evidence id, a stitched quotation, or a vendor claim of independent testing is rejected — never promoted to a verified fact.
- Industry, demand and competitive research are the core. Opportunity hypotheses and product recommendations are generated only when explicitly requested.

</details>

## Versions and documentation

Use `main` for the current Skill. To reproduce [v1.0.0b1](https://github.com/NextVariable/FirstHint/tree/v1.0.0b1), substitute `--branch v1.0.0b1` in a separate directory. The Python version alone does not identify the Skill revision. Record the commit with `git rev-parse HEAD`.

[Documentation and archive](docs/README.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
