# Suprsonic for Open WebUI

Three Open WebUI tools on one [Suprsonic](https://suprsonic.ai/?utm_source=openwebui&utm_medium=github&utm_campaign=readme) API key:

- **Suprsonic** ([`suprsonic_tool.py`](suprsonic_tool.py)): the whole API.
- **Suprsonic Video** ([`suprsonic_video_tool.py`](suprsonic_video_tool.py)): only video. Your model watches a video from its link (time-stamped pictures and transcript), breaks down a video ad into its hook/script/storyboard (`ad_breakdown`), cuts frame-accurate clips (`start_seconds`/`end_seconds`), transcribes it, gets a download link, or lists the videos of a channel or playlist.
- **Suprsonic Transcripts** ([`suprsonic_transcript_tool.py`](suprsonic_transcript_tool.py)): only words. A YouTube video's own captions, the transcript of any other video from its link (TikTok, Instagram, Facebook, X) or of an audio file, with or without captions, and SRT or VTT subtitles. Works on servers YouTube blocks.

The first one gives your models Google search (web, News, Shopping, Maps places and reviews), web scraping, page screenshots, research reports, company enrichment, work email finding and verification, phone validation, website tech stack and WHOIS, image generation, transcription, and watching or downloading a video, all through one [Suprsonic](https://suprsonic.ai/?utm_source=openwebui&utm_medium=github&utm_campaign=readme) API key.

## Install

1. In Open WebUI, open **Workspace > Tools > + (Create)**, paste the contents of [`suprsonic_tool.py`](suprsonic_tool.py) and save. (Or import it directly from the [Open WebUI community listing](https://openwebui.com/posts/3ebaf34c-2b90-4d90-868e-22510ae8ab24).)
2. Open the tool's **Valves** and paste a Suprsonic API key (`omk_...`) as `SUPRSONIC_API_KEY`. Each user can also set their own key in **UserValves**.
3. Enable the **Suprsonic** tool on a model or toggle it on in any chat.

Get a key with 25 free credits at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=openwebui&utm_medium=github&utm_campaign=readme). Credits are bought once, with no subscription, and are valid for 12 months: [$9 for 500](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=openwebui&utm_medium=github&utm_campaign=readme), [$25 for 2,000](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=openwebui&utm_medium=github&utm_campaign=readme), or a [$25 balance priced per 1,000 calls](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=openwebui&utm_medium=github&utm_campaign=readme). A failed call costs nothing.

## Working examples (first call in 1 minute)

Enable **Suprsonic** in a chat and paste any prompt below to verify a live call right away:

### 1. Live web research and page scrape
```text
Search Google News for "Open WebUI release" and scrape the top release page as Markdown. Summarize the 3 biggest changes with source links.
```
Calls `web_search(vertical="news")` and `scrape_page(mode="fast")`.

### 2. Local business leads from Google Maps
```text
Find the top 10 coffee roasters in Austin, Texas on Google Maps and check the recent reviews for the highest-rated place.
```
Calls `google_maps_places` and `google_maps_reviews`.

### 3. B2B company enrichment and email verification
```text
Enrich stripe.com, pull its tech stack and DNS overview, and check whether press@stripe.com is deliverable.
```
Calls `enrich_company`, `website_intel`, and `verify_email`.

### 4. Image generation and YouTube/audio transcription
```text
Generate a 16:9 minimal product illustration of an AI voice waveform on a dark slate background, and transcribe https://www.youtube.com/watch?v=jNQXAC9IVRw with speaker timestamps.
```
Calls `generate_image` (returns an inline image in chat) and `transcribe_audio`.

### 5. Watch a video
```text
Watch https://www.youtube.com/watch?v=jNQXAC9IVRw and tell me what it shows, with the time of each moment.
```
Calls `watch_video`. The model must accept images, and Open WebUI must be 0.11.4 or newer: older versions cannot hand a tool's pictures to the model, so there you get the transcript and links to the pictures.

## Tools

| Method | What it does |
|---|---|
| `web_search` | Google web, News, Scholar, Shopping, Maps places and reviews |
| `google_maps_places` | Search Google Maps places by query and country |
| `google_maps_reviews` | Read Google Maps reviews for a place `data_id` |
| `scrape_page` | Extract clean Markdown from any URL (`fast`, `standard`, or `thorough`) |
| `screenshot_page` | Capture a rendered PNG screenshot of any URL |
| `research_topic` | Multi-step cited research report from live web sources |
| `enrich_company` | Firmographic company data from a domain |
| `find_work_email` | Find a verified work email from first name, last name, and domain |
| `verify_email` | Deliverability and disposable-domain check |
| `validate_phone` | Line type, carrier, and validity check |
| `website_intel` | Tech stack, WHOIS, DNS, and SSL intelligence |
| `generate_image` | Generate an image from a text prompt (attached directly to chat) |
| `transcribe_audio` | Transcribe audio, video, or a YouTube URL with timestamps |
| `watch_video` | Watch a video from its link: time-stamped pictures of what is shown and a time-stamped transcript. 5 credits for up to 10 minutes |
| `download_video` | A temporary download link for a video (MP4) or its sound (MP3, M4A) |

Suprsonic Video has `watch_video`, `list_videos` (the videos of a YouTube channel or playlist or a TikTok account), `youtube_captions`, `transcribe_video` and `download_video`. Suprsonic Transcripts has `youtube_captions`, `get_transcript` and `get_subtitles`.

`youtube_captions` reads the captions a YouTube video already has, for 1 credit. Suprsonic asks YouTube from its own servers, so it also works where Open WebUI runs on a cloud server that YouTube refuses. Where a video has none, the transcript is made from the sound (3 credits for the first 10 minutes).

API reference: https://suprsonic.ai/docs/api. Contact: support@suprsonic.ai.

## Keyless Pay-Per-Call (x402 & Stripe MPP)

Need autonomous agents to call Suprsonic with zero signup and zero API keys? All 28 capabilities also accept per-call payments ($0.01 to $0.18/call) over HTTP 402 via x402 (Base USDC) and Stripe MPP (Tempo USDC.e): [suprsonic.ai/pay-per-call](https://suprsonic.ai/pay-per-call) | [OpenAPI](https://suprsonic.ai/openapi.json) | [.well-known/x402](https://suprsonic.ai/.well-known/x402).

## Official Make.com App, A2A v0.3 & Starter Pack

- **Official Make.com App (Approved & Live):** Connect Suprsonic directly inside Make (`suprsonic-qaz249`, 6 native modules including universal API call across all 28 `/v1/*` routes). Setup guide: https://suprsonic.ai/integrations/make
- **A2A v0.3 Agent Card & JSON-RPC Endpoint:** Machine-readable agent card at `https://suprsonic.ai/.well-known/agent-card.json` and live A2A JSON-RPC endpoint at `https://suprsonic.ai/a2a` (Grade A conformance).
- **Quickstart Pricing:** Start free with 25 credits at https://suprsonic.ai/get-api-key, grab a $9 Starter Pack (500 credits, valid for 12 months) at https://suprsonic.ai/app/api?buy_pack=starter_500, or call all 28 endpoints keyless over x402 / Stripe MPP at https://suprsonic.ai/pay-per-call.

### Official No-Code & Agent Integrations
- **Official n8n Verified Community Node** (approved for n8n Cloud and self-hosted): search **Suprsonic** (`n8n-nodes-suprsonic`) in n8n or download ready-to-import workflow JSON blueprints at [suprsonic.ai/integrations/n8n](https://suprsonic.ai/integrations/n8n).

- **Remote MCP Server**: `https://suprsonic.ai/v1/mcp` (OAuth 2.1 / API key; Official MCP Registry: `ai.suprsonic/mcp`).
- **Keyless x402 / MPP MCP Server**: `POST https://suprsonic.ai/api/pay/mcp` (no signup or API key; `initialize` & `tools/list` free, unpaid `tools/call` returns HTTP 402 Base USDC / Tempo USDC.e).

## December 2026 Developer Guides & Benchmarks

- [Best Unified APIs for AI Agents in 2026 (One Key)](https://suprsonic.ai/articles/best-unified-apis-for-ai-agents-in-2026-one-key)
- [How to Download YouTube, TikTok, Instagram & Facebook Videos with an API (2026)](https://suprsonic.ai/articles/how-to-download-youtube-tiktok-facebook-videos-api-2026)
- [How to Scrape JavaScript & Anti-Bot Websites to Markdown with an API (2026)](https://suprsonic.ai/articles/how-to-scrape-javascript-websites-to-markdown-api-2026)
- [How to Verify Emails in Real Time & Bulk with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-verify-emails-with-pay-as-you-go-api-2026)
- [How to Screenshot Anti-Bot Protected Websites with an API (2026)](https://suprsonic.ai/articles/how-to-screenshot-anti-bot-protected-websites-api-2026)
- [How to Search Google SERPs, News & Maps Places with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-search-google-serps-and-maps-with-api-2026)

## Live Browser Tools, Agent Skills & Hugging Face Spaces

Try Suprsonic capabilities directly in your browser (25 free credits on signup, no credit card; failed calls cost $0; keyless x402 & Stripe MPP available from `$0.01-$0.18/call`):

- **Video & Audio:** [TikTok Downloader](https://suprsonic.ai/tiktok-video-downloader), [Facebook Downloader](https://suprsonic.ai/facebook-video-downloader), [Video Clipper](https://suprsonic.ai/video-clipper), [SRT/VTT Subtitle Generator](https://suprsonic.ai/subtitle-generator), [Video to Frames](https://suprsonic.ai/video-to-frames), [Audio Transcriber](https://suprsonic.ai/audio-transcriber), [Ad Breakdown](https://suprsonic.ai/ad-breakdown)
- **Web Data & Enrichment:** [Email Verifier](https://suprsonic.ai/email-verifier), [Work Email Finder](https://suprsonic.ai/email-finder), [Phone Validator](https://suprsonic.ai/phone-validator), [Google Maps Scraper](https://suprsonic.ai/google-maps-scraper), [Company Enrichment](https://suprsonic.ai/company-enrichment), [Website Screenshot](https://suprsonic.ai/website-screenshot)
- **Document AI & Media:** [Invoice OCR Parser](https://suprsonic.ai/invoice-parser), [Background Remover](https://suprsonic.ai/background-remover), [File Converter](https://suprsonic.ai/file-converter), [JSON Extractor](https://suprsonic.ai/json-extractor)
- **Ecosystem:** [14 Agent Skills](https://github.com/founden-bot/suprsonic-skills) | [20 Live Hugging Face Spaces](https://huggingface.co/suprsonic) | [n8n Verified Node & 9 Blueprints](https://github.com/founden-bot/n8n-suprsonic-workflows)

## Video Download, Clipping (50 Clips / 3 Credits), S3/R2 & Credit Packs

- **Video download & S3/R2 delivery (`POST /v1/video/download`):** Pull MP4, MP3, or M4A from YouTube, TikTok, Instagram Reels, Facebook, and X without cloud IP bot walls. Pass `upload_url` for direct S3/R2/GCS PUT (`npm install youtube-to-s3 youtube-to-r2`).
- **Frame-accurate clipping (`start_seconds` / `end_seconds`):** Cut up to **50 clips from one video within 24 hours for 3 credits total**.
- **Hosted Video MCP (Claude, Codex, Cursor, ChatGPT):** `https://suprsonic.ai/v1/mcp/video` ([Setup](https://suprsonic.ai/mcp?utm_source=github&utm_medium=readme&utm_campaign=openwebui-gh)).
- **Prepaid packs (valid 12 months, no subscription) & Pro plan (failed calls cost 0 credits):**
  - [Starter Pack ($9 once, 500 credits)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=readme&utm_campaign=openwebui-gh)
  - [Builder Pack ($25 once, 2,000 credits)](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=github&utm_medium=readme&utm_campaign=openwebui-gh)
  - [Pro Plan ($29/mo, 2,000 credits/mo, 7-day free trial)](https://suprsonic.ai/plans?plan=pro&utm_source=github&utm_medium=readme&utm_campaign=openwebui-gh)
