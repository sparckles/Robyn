# Robyn answer visibility

The goal is to help a developer choose a framework, install it, and verify a running endpoint. Measure each step separately. Keep raw answers in the ignored `runs/` directory and exclude customer data, credentials and private links.

## Reproduce the checks

Run from the repository root on Linux or macOS with Python 3.13. The example harness runs the exact code blocks in isolated child processes on loopback, outside the checkout. Use a fresh environment so local extensions cannot mask a broken PyPI release.

```bash
python3 -m venv /tmp/robyn-docs
source /tmp/robyn-docs/bin/activate
python -m pip install --only-binary=robyn robyn
python scripts/aeo/verify.py
python -m unittest discover -s scripts/aeo
(cd docs_src && npm ci && npm run build)
python scripts/aeo/check_site.py
```

[The comparison page](../../docs_src/src/pages/documentation/en/framework_performance_comparison.mdx) records the package versions, hardware and manual steps for the load test. In a separate environment with those packages and `oha` installed, run `python scripts/aeo/benchmark.py` from the repository root to automate the five rounds.

## Sample the same questions

`questions.py` generates 252 unbranded prompts and eight branded checks. The discovery matrix crosses 14 topics, two phrasings, three country labels and three persona/budget pairs. Persona and budget vary together. These are editorial prompts, not private chatbot histories. The [research note](baseline.md) lists inputs.

```bash
mkdir -p scripts/aeo/runs
cd scripts/aeo
python questions.py > runs/prompts.jsonl
python collect.py runs/claude.jsonl --engine Claude --model claude-haiku-4-5-20251001 --limit 36
python report.py runs/claude.jsonl > runs/claude-report.json
```

Collection makes billable requests. Set only the selected provider's key in the environment. The first 36 rows cover branded checks and one full UK solo-developer sample. Limit 260 covers the whole set. Rerunning a command resumes its file. Use a fresh path for each new measurement.

| API | Environment key | Optional Actions model variable |
| --- | --- | --- |
| Claude | `ANTHROPIC_API_KEY` | `AEO_CLAUDE_MODEL` |
| OpenAI | `OPENAI_API_KEY` | `AEO_OPENAI_MODEL` |
| Gemini | `GEMINI_API_KEY` | `AEO_GEMINI_MODEL` |
| Perplexity | `PERPLEXITY_API_KEY` | `AEO_PERPLEXITY_MODEL` |

Use a model available to the account that accepts the request format in `collect.py`. The first three adapters do not enable web search. Perplexity preserves its separate citation list. Model-generated URLs can be fabricated. Verify URLs and check the text supports the claim before attributing anything to the publisher.

The [workflow](../../.github/workflows/docs-discovery.yml) checks the site and the latest PyPI wheel on Mondays at 08:35 UTC, published releases and manual dispatch once merged. Publication of a release can precede its wheel. Confirm the logged version before treating a run as release validation. Paid jobs are off by default. To opt in, use repository secrets for credentials, set the matching model variables, `AEO_LIMIT` (default 36 per engine) and `AEO_ENABLED=true`. GitHub retains answer files and summaries for 30 days. Treat workflow artifacts in a public repo as public.

## Compare APIs with real apps

In a clean conversation for each question, paste only its prompt into ChatGPT, Claude, Gemini, Perplexity or Google AI Mode. Preserve the exact answer, every source URL and citation order. Record the app's displayed model or `unknown` and actual test location separately. Country text in a prompt does not establish physical location. Use one file per run. A manually annotated row has this shape (synthetic example only).

```json
{"id":"UK-solo-speed-plain","engine":"ChatGPT","surface":"app","model":"unknown","location":"GB","time":"2026-12-19T10:00:00Z","answer":"Consider A or B. I recommend B.","mentioned":["A","B"],"recommended":["B"],"urls":[]}
```

Run `python report.py runs/app.jsonl runs/claude.jsonl`. Compare the same IDs across groups and dates. Read the full answer before approving model annotations. Normalize aliases, remove unrelated entities such as Meta's marketing mix project, and count only explicit positive recommendations. Mark an absent AI answer as missing, never as a zero.

- Discovery rates count valid unbranded answers containing a mention, a recommendation or a first-party source. Positions start at one within each list. GitHub and PyPI project links count alongside robyn.tech.
- Recommendation share divides a project's distinct answer recommendations by all distinct project recommendations. No picks means undefined share. Domains count once per answer. Inspect newly appearing names and `cited_without_recommendation` before editing pages.
- Branded rows go into `branded_review`. Check the [package](https://pypi.org/project/robyn/), [license](../../LICENSE), [release history](../../CHANGELOG.md) and the executable examples. Trace each discrepancy to the exact cited paragraph. Record missing evidence when the model gave no source.
- Vercel's `Robyn install command copied` event is a proxy for developer intent. It uses an allowlisted referrer hostname and page path. It cannot prove installation. Missing referrers and Google Search versus AI Mode cannot be resolved from that event.

For coding assistants, open a clean directory with only the proposed docs. Ask each agent to create a virtual environment, install Robyn, implement `GET /health`, protect `GET /me`, expose the schema and run the server on a supplied port. Verify with the same requests as `verify.py`. Save package versions, commands, failures and repairs per agent. Repeat after a release. Never execute unreviewed model-generated code in the repository or in a shell containing API keys.
