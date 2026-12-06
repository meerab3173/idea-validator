# DDR-005: Collect data only through official APIs and open datasets, and respect robots.txt

**Status:** accepted · **Date:** 2026-12-03 · **Modules:** M5 (tool layer), M6 (scouts)

## Context
The knowledge base needs thousands of real idea cards (problems, products, repositories). Scraping websites would be faster to write but can break their terms of use, gets blocked, and returns messy HTML. All internet access in the cluster already goes through M5 (DDR-003), so M5 is the one place to enforce collection rules.

## Decision
- Collect only from **official APIs and open datasets**: the YC companies open dataset (yc-oss), the Hacker News Algolia API, and the GitHub REST search API with a token that has no scopes.
- M5 enforces, in this order: **allow-list → robots.txt → per-domain rate limit → cache → fetch → sanitise**. A host that is not on the allow-list is refused.
- robots.txt is read once per host and cached for 24 hours. Hosts that are pure APIs and publish no robots.txt are treated as allowed.
- Each allowed host has its own rate (for example api.github.com = 0.5 requests/s), read from the `ALLOW_LIST` setting, so we never send bursts.
- Fetched text is sanitised (scripts, markup and prompt-injection phrases removed) before it reaches any agent, because web text is untrusted input.
- The hosted-model proxy (`/llm/v1/chat/completions`) also lives in M5, so model calls follow the same allow-list and rate limits.

## Consequences
- (+) Legal, stable and reproducible collection; a dated snapshot in `data/snapshot/` lets the system run even if a site is down.
- (+) One place to audit: every outbound request is logged and counted by M5.
- (−) Fewer sources than scraping would give (no Reddit without an approved app, no Product Hunt without a token), so some niches have thin evidence. This is visible in the evaluation as INSUFFICIENT_EVIDENCE verdicts.
- (−) API rate limits make a full re-ingest slow (minutes, not seconds); scouts therefore run as scheduled CronJobs and ingest in batches of 50.
