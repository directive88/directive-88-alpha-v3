# Cloud Infrastructure (Non-Secret Reference IDs)
- **Cloudflare Account ID:** `4db87ed48a72c83b0b0ad8a4b82e6c87`
- **Cloudflare Zone (`directive88.org`):** `a21b9687ba9322c9f69764ea5cf571e0` (Google Search Console TXT verified, Cloudflare Web Analytics enabled, always HTTPS on, HSTS + `nosniff`, Early Hints on, Email Routing active forwarding `hello@directive88.org` -> `leemo.od14@gmail.com`)
- **Cloudflare Pages Project:** `directive-88-alpha` (ID `77c1c367-531c-4bfd-9248-b27521116489`, GitHub `main`, publish dir `site`, Pages Functions enabled)
- **Cloudflare D1 Database:** `directive-88-subscribers` (ID `f62f8c58-fecc-4df3-b0dd-5eb1b1fdec24`, bound as `SUBSCRIBERS_DB`; columns: `id`, `email`, `subscribed_at`, `source`, `country`, `status`, `unsubscribe_token`, `unsubscribed_at`, `cadence`; also hosts `entry_views_daily`)
- **Resend Email Relay:** Verified domain `relay.directive88.org` (region `ap-northeast-1`, ID `22ebca73-ae0e-4e0a-baed-97f78ddab6a2`, sender `Directive 88-Alpha <dispatch@relay.directive88.org>`, `Reply-To: hello@directive88.org`, DKIM/SPF/DMARC configured in Cloudflare DNS). Scoped production key name: `Directive 88-Alpha Production Sending`.
- **Secrets & Variables Configured Outside Git:**
  - Cloudflare Pages Production env vars: `RESEND_API_KEY` (stored as encrypted `secret_text`), `REPLY_TO=hello@directive88.org` (`plain_text`)
  - GitHub Actions Secrets: `GEMINI_API_KEY`, `RESEND_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_D1_DATABASE_ID`, `CLOUDFLARE_API_TOKEN` (Account → D1 → Read)
  - GitHub Actions Variables: `REPLY_TO=hello@directive88.org`
