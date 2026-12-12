# Money Opportunity Radar

Public US and Texas promotion intelligence: weekly research, economics, dashboard, history, GitHub Issues and Telegram. **No paid API key required for the active workflow.**

## Open the dashboard

- [Latest Markdown dashboard](DASHBOARD.md)
- [Issue archive](https://github.com/manxeon31/money-opportunity-radar/issues)
- [Interactive dashboard](https://manxeon31.github.io/money-opportunity-radar/) (requires Pages activation)
- [Historical snapshots](data/history) and [current JSON](data/active.json)

The browser dashboard filters categories/deadlines, sorts by net return/capital/deadline, includes a profitability calculator, and tracks personal status locally. The initial five-offer snapshot was imported from issue #1; its net estimates are illustrative upper bounds.

## No-additional-API-cost operation

The existing ChatGPT scheduled task is the web research engine. Every Sunday around 9 AM Central it verifies public offers against official provider terms, publishes a dated issue, and writes a structured snapshot to data/incoming.json. Keep that task active.

GitHub Actions processes the incoming snapshot on push and checks for missed updates every three hours. It validates fields, recalculates economics, saves history, refreshes the dashboard and sends one digest per snapshot date. Telegram expiration checks run around 8:37 AM Central daily; the workflow uses UTC schedules with a local-time guard for DST. No third-party LLM API is called by this workflow. Standard GitHub-hosted runners in this public repository are free under current GitHub billing policy.

## Test or activate

1. Keep repository secrets **TELEGRAM_BOT_TOKEN** and **TELEGRAM_CHAT_ID** in [Actions secrets](https://github.com/manxeon31/money-opportunity-radar/settings/secrets/actions). The separate [Telegram Test](https://github.com/manxeon31/money-opportunity-radar/actions/workflows/telegram-test.yml) remains available.
2. Open [Money Opportunity Radar workflow](https://github.com/manxeon31/money-opportunity-radar/actions/workflows/radar.yml) and choose **Run workflow**, branch main.
   - **send-current**: send a digest from the current snapshot, including its date. Can resend a previous digest.
   - **sync**: process new incoming data and notify if not already sent; does nothing if no new scan is available.
   - **expiry**: check today's deadlines.
   - **pages**: publish the existing website if Pages is enabled.
   - **telegram-test**: send a simple message.
3. No OPENAI_API_KEY, GEMINI_API_KEY, or RADAR_ENABLED variable is required. The legacy optional paid scanner in radar.py is not used by the active workflow; do not run its scan or dry-run modes.
4. Optional website: in [Pages settings](https://github.com/manxeon31/money-opportunity-radar/settings/pages), select GitHub Actions as source. Set repository [variable](https://github.com/manxeon31/money-opportunity-radar/settings/variables/actions) **PAGES_ENABLED=true** and run mode pages. Future successful syncs with changed dashboard data redeploy it.

## Research quality and economics

The research task covers checking/savings, brokerage/IRA, cards, government/utility rebates, telecom, eligible settlements and incremental cashback/referrals. It favors incremental pre-tax net of at least USD 100, low effort and short holding periods. Official source URLs and material conditions must be included; unknowns and source gaps are disclosed. The GitHub bridge validates the format and numerical assumptions but does not independently browse sources or fact-check the AI research. Offers can change or be personalized; confirm terms directly. This is not exhaustive market coverage.

Net = gross reward minus fees, incremental spending, transfer costs, lost rewards and opportunity cost. Opportunity cost = locked capital × (cash benchmark APY − offer APY) / 100 × holding days / 365. Deposit throughput is not locked capital. No annualized yield for zero locked capital. Income taxes and individual eligibility are excluded.

## Reliability and privacy

- Weekly digest, deadline alerts 14, 7, 3, 1 and 0 days before expiry, and stale-snapshot warnings. Delivery is best effort; a successful Telegram API response does not prove device receipt.
- GitHub Actions schedules can be delayed or skipped, and public repository schedules may be disabled after 60 days of inactivity. Review Actions logs if a report or digest is missing.
- Delivery state is stored in data/delivery.json (dates only); retries after a failed state commit can duplicate a message. A new snapshot is accepted only if its date is newer than the active dashboard; same-date corrections require manual review.
- Public repository: no personal financial information, account details, credentials or individual referral codes. Personal reward statuses remain in the browser. Never commit exported status files.
- Offline tests run before workflow execution. End-to-end research-to-Telegram sync must still be verified with a fresh scheduled snapshot. No accounts are opened or money moved.

## Cash Yield Radar

Weekly research also covers competitive insured savings and CDs, Treasury bills by maturity, and government money market funds (including SPAXX). A separate Telegram digest lists dated rates, terms, minimums, liquidity, protection, restrictions, taxes and direct provider links. These rates use distinct conventions (APY, Treasury auction investment rate, 7-day fund yield) and are not one-off bonuses. The USD 100 promotional net filter does not apply. Stale rates are excluded from Telegram (8 days for bank/fund rates, 35 days for Treasury auctions); historical auction rates do not guarantee the next auction rate. The Markdown dashboard and JSON history include the new section; the existing interactive bonus dashboard does not yet display it. No paid API key is needed. Initial imported snapshots may omit cash yields until a new scan is processed.

## Weekly Personal Capital Efficiency Framework

See [FRAMEWORK.md](FRAMEWORK.md) for seven research modules, prioritization, evidence and the weekly decision cycle. The Sunday research report starts with the top three suggested evaluations, what changed, investigation gaps and next review dates. Telegram sends a prioritized action brief before the original bonus and yield digests. Public action IDs, first-seen dates, research statuses and change flags are preserved in data/active.json and dated history. Omitted unresolved leads are carried forward as needing recheck rather than assumed completed. The Markdown dashboard includes the full public research queue; the browser dashboard still primarily displays bonus offers.

Download [the blank personal tracker CSV](templates/private-tracker-template.csv) and fill it locally to record actual qualification, payout, net proceeds, realized savings, time, deadlines and next steps. Personal execution is not automatically observed. Do not upload filled copies to this public repository. The public queue tracks research, not personal financial activity.
