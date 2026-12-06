# DDR-005: Collect data only through official APIs, behind robots.txt and rate limits in M5

**Title:** Collect data only through official APIs and open datasets, enforced in the tool layer (M5)
**Status:** Accepted (2026-12-03)

**Context:** The knowledge base needs thousands of real idea cards. Scraping websites is faster to write but can break terms of use, gets blocked, returns messy HTML and can carry prompt-injection text. The project rules require official APIs or pages that allow it, robots.txt and rate limits, and no private data. All internet access already goes through M5 (DDR-003).

**Options:** (1) Scrape product and forum pages directly. (2) Use official APIs and open datasets only, with no extra checks. (3) Official APIs and open datasets, with every request passing allow-list → robots.txt → per-domain rate limit → cache → fetch → sanitise in M5.

**Decision:** Option 3. Sources: the YC companies open dataset (yc-oss), the Hacker News Algolia API and the GitHub REST search API with a no-scope token. robots.txt is cached per host for 24 h; pure API hosts without robots.txt are allowed. Each host has its own rate in `ALLOW_LIST` (for example api.github.com = 0.5 requests/s). The hosted-model proxy lives in M5 too, so model calls obey the same allow-list and rate limits (we used this to keep free-tier model calls under the provider's per-minute cap).

**Why:** It is legal, stable and reproducible, and there is one place to audit: every outbound request is logged and counted by M5. Sanitising in M5 means agents never see raw web text. Result: 9,173 cards (YC 6,414, Hacker News 1,372, GitHub 1,386) with no blocked requests and no private data.

**Cost:** Fewer sources than scraping (no Reddit without an approved app, no Product Hunt without a token), so some niches have thin evidence, which shows up as INSUFFICIENT EVIDENCE verdicts. API rate limits make a full re-ingest take minutes, so scouts run as scheduled CronJobs and ingest in batches of 50.

**AI use:** Drafted with AI from our M5 code and ingestion logs; sources, rates and card counts checked against `kb/stats` and the `ALLOW_LIST` setting by us.
