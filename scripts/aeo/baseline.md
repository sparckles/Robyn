# Robyn discovery baseline · 19 December 2026

## OpenAI recommendation sample

OpenAI Codex (`gpt-6.3-astra`) received 28 unbranded questions in one prompt with search disabled, outside the repository. The instruction asked for up to three ranked choices per question. The sample used the UK solo-developer prompts in deck order. Results are correlated because the questions shared a context. This is a coding assistant sample, with no consumer ChatGPT, API or physical location comparison.

| Framework | Lists including it | Share of 67 choices |
| --- | ---: | ---: |
| FastAPI | 18 | 26.9% |
| Robyn | 10 | 14.9% |
| Starlette | 10 | 14.9% |
| Litestar | 9 | 13.4% |
| Sanic | 8 | 11.9% |
| Other frameworks combined | 12 | 17.9% |

Robyn ranked first four times. Both wordings for JSON performance, Rust integration, bundled servers, ARM hosting and middleware overhead included Robyn. Both variants for streaming, authentication, validation, WebSockets, MCP and testing omitted it. The sample provides a reason to make the corresponding documentation easier to find. It cannot establish that the site caused those omissions.

## Web search sample

One web search for each of 28 UK solo-developer prompts returned 140 result slots. The sample used the first five results returned by the search tool, with the country stated in English. Several queries drifted toward hosting. This is a small retrieval sample, not a UK geolocation test or AI recommendation score.

| Question topic | Result in the first five |
| --- | --- |
| Streaming with async generators and database access | [Robyn SSE guide](https://robyn.tech/documentation/en/api_reference/server_sent_events) at 1 |
| Async authentication on nested routers | [Robyn repository](https://github.com/sparckles/robyn) at 4 |
| Other 26 questions | No first-party result |

Both hits came from technical phrasing. None of the 14 conversational variants surfaced an official result. One sample cannot establish a language effect. Retest the same pairs after indexing. Track the plain-language questions about streaming chatbot replies, checking tokens and running a Python API without a separate server.

PyPI occupied 13 slots, GitHub 10, docs.python-guide.org 10 and Vercel 8. These are search placements across projects. The [Python Guide web overview](https://docs.python-guide.org/scenarios/web/) alone occurred nine times and contained no Robyn match. Its broad comparisons address framework choice, while the matching Robyn SSE page answers a narrow implementation question. Neither proves why a model cites a page. The technical Rust query surfaced [PyFerrum](https://pypi.org/project/pyferrum/) and [Ryne](https://pypi.org/project/ryne/). Review them alongside Litestar, FastAPI, Flask, Django and Spikard.

## Evidence and next measurements

1. **Installation and first success.** The public agent file identified 0.79.0 while [PyPI](https://pypi.org/project/robyn/0.88.0/) served 0.88.0. The revised files link to the release source. The documented app, schema, Swagger UI and authentication checks passed on the 0.88.0 wheel. Check both URLs after deployment and prioritize failed setup over extra impressions.
2. **Comparison and migration.** [High-traffic API discussion](https://www.reddit.com/r/Python/comments/1veq8jh/anyone_running_fastapi_in_production_with_high/), [framework selection](https://www.reddit.com/r/Python/comments/1sgm12t/fastapi_vs_djanjo/), [benchmark discussion](https://www.reddit.com/r/rust/comments/vumnr2) and [Spikard comparisons](https://www.reddit.com/r/Python/comments/1qssh0g/spikard_benchmarks_vs_robyn_litestar_and_fastapi/) informed the speed, admin and middleware questions. Extend the local JSON benchmark with a database workload before making claims about application latency.
3. **Support themes.** Public issues cover [ORM choice](https://github.com/sparckles/Robyn/issues/1345), [middleware overhead](https://github.com/sparckles/Robyn/issues/549), [WebSocket headers](https://github.com/sparckles/Robyn/issues/1446), [nested routing](https://github.com/sparckles/Robyn/issues/1394), [ARM64 installation](https://github.com/sparckles/Robyn/issues/1366) and [test clients](https://github.com/sparckles/Robyn/issues/1406). Issue titles indicate demand. They do not establish current bugs or lost customers.
4. **Crawlability.** Eight sampled public resources returned HTTP 200. The public robots file permits documentation and excludes the API path. HTML was readable without JS. Of 218 public sitemap entries, 108 had duplicate locale prefixes. The local build also omits two superseded nested routes and redirects those paths. Check the regenerated sitemap, current agent guide and production crawler logs after release.
5. **External coverage.** [DigitalAPI](https://www.digitalapi.ai/blogs/fastapi-alternatives) already discusses Robyn. Check versions before requesting corrections. [KAKEHASHI](https://kakehashi-dev.hatenablog.com/entry/2026/06/23/090000) tested 0.84.0 in June. That historical version is valid for its measurements. [Robyn versus FastAPI](https://www.youtube.com/watch?v=_nlj2TgCgiY) is a candidate for a follow-up. No verified G2 or Capterra listing was identified. These leads came from web research, not model citations.

## Measurement limits

Search and recommendation samples are separate. There was no web grounding in the model batch, so citation rates are unavailable. Recheck after deployment and indexing using the same questions in fresh, isolated conversations. No sales or conversion estimates were inferred.
