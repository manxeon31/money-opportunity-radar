# Money Opportunity Radar

Public US and Texas promotion intelligence. Research, economics, dashboard, GitHub Issues, historical snapshots and Telegram alerts.

## Open the dashboard

- [Latest Markdown dashboard](DASHBOARD.md) (works immediately in GitHub)
- [Issue archive](https://github.com/manxeon31/money-opportunity-radar/issues)
- [Interactive dashboard](https://manxeon31.github.io/money-opportunity-radar/) (available only after Pages activation)
- [Historical snapshots](data/history) and [current JSON](data/active.json)

The browser dashboard filters category and deadlines, sorts by net return/capital/deadline, includes a profitability calculator, and tracks personal status locally in the browser. No tracking data is sent to this public repository; export statuses for your own backup. The initial five-offer snapshot was imported from issue #1; standalone live verification is pending. Its net estimates are illustrative upper bounds.

## Activate standalone workflow

1. In [Actions secrets](https://github.com/manxeon31/money-opportunity-radar/settings/secrets/actions), create these **repository secrets**:
   - **OPENAI_API_KEY**: billed OpenAI API project key with Responses and web-search access (ChatGPT subscription does not cover API charges).
   - **TELEGRAM_BOT_TOKEN**: a token from BotFather; you can reuse an existing bot if desired. Never paste it in chat, issue or commit.
   - **TELEGRAM_CHAT_ID**: your intended recipient's numeric chat ID (or eligible channel username). Start the bot in Telegram first. Reuse your existing chat ID if it is the same chat.
2. [Open Actions](https://github.com/manxeon31/money-opportunity-radar/actions), choose **Money Opportunity Radar**, then **Run workflow** on main with mode **telegram-test**. This only sends a test; no OpenAI API key is required. Check that the message reaches your intended Telegram chat.
3. Run **dry-run** to exercise the paid web research and audit without publishing or sending a report. Read the workflow log. Run **publish** only when ready; it updates the dashboard, publishes the dated issue and sends Telegram.
4. In [Actions variables](https://github.com/manxeon31/money-opportunity-radar/settings/variables/actions), set **RADAR_ENABLED** to **true** only after successful testing. This enables the scheduled weekly scan (Sunday 9:17 AM Central) and daily deadline checks (8:17 AM Central). Existing ChatGPT scheduling is a separate fallback; pause it once standalone delivery is confirmed to avoid duplicate research.
5. Optional variables: **OPENAI_MODEL** (defaults to gpt-5-mini; requires web search and structured outputs support); **BENCHMARK_APY** (defaults to illustrative 3.0 percent; set your preferred cash benchmark). Two web-enabled API calls per nonempty scan; each limited to 15 tool calls and 10,000 output tokens. Configure spending alerts and review usage. No paid API calls for Telegram test, expiration check or Pages-only deployment.
6. To activate the interactive site, open [Pages settings](https://github.com/manxeon31/money-opportunity-radar/settings/pages), select **GitHub Actions** as the publishing source, then set repository variable **PAGES_ENABLED=true**. Run mode **pages** on main. This deploys the current snapshot without calling OpenAI or Telegram. Future successful publishes redeploy it. The Markdown dashboard works regardless of Pages.

## Telegram setup details

If you already have the bot token and chat ID for another project, copy them directly into this repository's Secrets settings from your own secure storage. Repository-level secrets are scoped to their repository; this project does not read secrets from another repository.

For a new bot: open [BotFather](https://t.me/BotFather), send /newbot and follow the instructions. Open the new bot's chat and send /start. To obtain your numeric chat ID, use the official Bot API getUpdates method locally; see [Telegram Bot API](https://core.telegram.org/bots/api#getupdates). If you have a running webhook or poller, avoid disrupting that bot and use the existing known ID or a new dedicated bot. Keep tokens out of browser history and terminal logs; do not use a third-party ID service with your token. The Telegram test confirms API acceptance; check the recipient device yourself.

## Research and calculations

The scanner discovers checking/savings, brokerage/IRA, cards, government/utility rebates, telecom, legitimate settlements and incremental cashback/referral offers. It favors offers with estimated incremental pre-tax net of at least USD 100, modest effort, short holding periods and low credit impact. The exact official URL must be present in research and independent audit search provenance. Unverifiable candidates are rejected. This is two AI passes, not a human guarantee or comprehensive market coverage. Primary terms may change, and estimates are conditional.

Net = gross reward minus fees, extra spending, transfer costs, lost rewards and simple opportunity cost. Opportunity cost = locked capital × (cash benchmark APY − offer APY) × holding days / 365. Deposit throughput is not locked capital. No annualized yield for zero locked capital. The default benchmark is an assumption, not a live rate quote. Taxes and individual eligibility are excluded. Report coverage gaps, new/changed flags and unknown inquiry status.

Reports are snapshots, not personalized financial guidance. The workflow publishes public offer information only. Personal reward statuses stay local to the browser. Do not commit private financial data or exported tracker files.

## Operation and limitations

- Telegram weekly digest plus deadline notices 14, 7, 3, 1 and 0 days before expiration, based on the most recent snapshot. A stale snapshot triggers a warning, not a verified offer alert.
- Failure alerts are attempted after workflow failure; if Telegram itself fails, check GitHub Actions. No guarantee of receipt. Scheduled GitHub runs may be delayed or skipped. Public repo schedules may be disabled after 60 days of inactivity.
- Research errors leave the prior dashboard intact; dated data and dashboard are committed before issue and notification. A same-day rerun can replace that day's data snapshot; issue creation checks exact dated title and skips existing titles. Reruns can resend Telegram. Review GitHub Issues and the dashboard if publication was partially successful.
- Offline tests: python3 -m unittest discover -s tests -v. These are run in the workflow before any live calls. They are not a full end-to-end verification.
- No accounts are opened, money moved, or purchases made by this project. No third-party Python packages required.
- Workflow uses the built-in GitHub token for publishing. Review branch protection, Actions permissions, and Pages settings if runs fail. Never add a token to tracked files.
