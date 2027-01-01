# Suprsonic for Open WebUI

Three Open WebUI tools on one [Suprsonic](https://suprsonic.ai/?utm_source=openwebui&utm_medium=github&utm_campaign=readme) API key:

- **Suprsonic** ([`suprsonic_tool.py`](suprsonic_tool.py)): the whole API.
- **Suprsonic Video** ([`suprsonic_video_tool.py`](suprsonic_video_tool.py)): only video. Your model watches a video from its link (time-stamped pictures and transcript), transcribes it, gets a download link, or lists the videos of a channel or playlist.
- **Suprsonic Transcripts** ([`suprsonic_transcript_tool.py`](suprsonic_transcript_tool.py)): only words. A YouTube video's own captions, the transcript of any other video from its link (TikTok, Instagram, Facebook, X) or of an audio file, with or without captions, and SRT or VTT subtitles. Works on servers YouTube blocks.

The first one gives your models Google search (web, News, Shopping, Maps places and reviews), web scraping, page screenshots, research reports, company enrichment, work email finding and verification, phone validation, website tech stack and WHOIS, image generation, text-to-speech, transcription, and watching or downloading a video, all through one [Suprsonic](https://suprsonic.ai/?utm_source=openwebui&utm_medium=github&utm_campaign=readme) API key.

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
| `transcribe_audio` | Transcribe a video from its link (YouTube, TikTok, Instagram and more) or an audio file, with speakers and timestamps |
| `watch_video` | Watch a video from its link: time-stamped pictures of what is shown and a time-stamped transcript. 5 credits for up to 10 minutes |
| `download_video` | A temporary download link for a video (MP4) or its sound (MP3, M4A) |

Suprsonic Video has `watch_video`, `list_videos` (the videos of a YouTube channel or playlist or a TikTok account), `youtube_captions`, `transcribe_video` and `download_video`. Suprsonic Transcripts has `youtube_captions`, `get_transcript` and `get_subtitles`.

`youtube_captions` reads the captions a YouTube video already has, for 1 credit. Suprsonic asks YouTube from its own servers, so it also works where Open WebUI runs on a cloud server that YouTube refuses. Where a video has none, the transcript is made from the sound (3 credits for the first 10 minutes).

API reference: https://suprsonic.ai/docs/api. Contact: support@suprsonic.ai.

## December 2026 Developer Guides & Benchmarks

- [Best Unified APIs for AI Agents in 2026 (One Key)](https://suprsonic.ai/articles/best-unified-apis-for-ai-agents-in-2026-one-key)
- [How to Download YouTube, TikTok, Instagram & Facebook Videos with an API (2026)](https://suprsonic.ai/articles/how-to-download-youtube-tiktok-facebook-videos-api-2026)
- [How to Scrape JavaScript & Anti-Bot Websites to Markdown with an API (2026)](https://suprsonic.ai/articles/how-to-scrape-javascript-websites-to-markdown-api-2026)
- [How to Verify Emails in Real Time & Bulk with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-verify-emails-with-pay-as-you-go-api-2026)
- [How to Screenshot Anti-Bot Protected Websites with an API (2026)](https://suprsonic.ai/articles/how-to-screenshot-anti-bot-protected-websites-api-2026)
- [How to Search Google SERPs, News & Maps Places with a Pay-As-You-Go API (2026)](https://suprsonic.ai/articles/how-to-search-google-serps-and-maps-with-api-2026)

## Q1 2027 Live Production Benchmark & 5-API Starter (Search, Scrape, Enrich, Speech, Image)

Measured across 100,000+ live production calls (`2026-12-02` to `2027-01-01 UTC`, independently verifiable via `curl -s https://suprsonic.ai/api/v1/reliability`; `5,257` failed calls in the last 7 days billed **`$0` / 0 credits**):

| Capability | Endpoint | 30-Day Success | p50 Latency | Credits / Call | Volume Balance Rate |
|---|---|---:|---:|---:|---|
| Google SERP Search | `POST /v1/search` (`serp`) | 99.9% | 1,236 ms | 1 | $3 / 1,000 calls |
| Web Scrape (Markdown) | `POST /v1/scrape` (`fast` / `standard`) | 86.5% / 85.2% | 1,975 ms / 2,047 ms | 1 / 2 | $1 / 1k or $5 / 1k |
| Company Enrichment | `POST /v1/companies/find` | 98.8% | 6,354 ms | 2 | $10 / 1,000 calls |
| Speech (TTS / STT) | `POST /v1/speech/synthesize` / `transcribe` | 97.4% / 96.9% | 3,179 ms / 606 ms | 2 | Credit packs / plans |
| AI Image Generation | `POST /v1/images/generate` | 100.0% | 8,004 ms | 1 to 5 | Credit packs / plans |

- **Zero-login live playground:** [suprsonic.ai/playground](https://suprsonic.ai/playground)
- **1-click OAuth MCP install:** [Install in Cursor](https://suprsonic.ai/mcp?client=cursor) | [Install in VS Code](https://suprsonic.ai/mcp?client=vscode) | [Claude Code & Codex](https://suprsonic.ai/mcp)
- **Prepaid Stripe packs (valid 12 months, optional Auto-Top-Up at 50 credits):** [$9 Starter Pack (500 credits)](https://suprsonic.ai/plans) | [$29 Developer Pack (2,500 credits)](https://suprsonic.ai/plans) | [Start 7-day Pro Trial ($0 today, 300 credits)](https://suprsonic.ai/app/subscription?plan=pro&sent_by=playground&screen_hint=signup)
- **CLI balance & refill:** `npx suprsonic credits` (or `suprsonic credits` via `pip install suprsonic`)
