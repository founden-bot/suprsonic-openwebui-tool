# Suprsonic for Open WebUI

One Open WebUI tool that gives your models Google search (web, News, Shopping, Maps places and reviews), web scraping, page screenshots, research reports, company enrichment, work email finding and verification, phone validation, website tech stack and WHOIS, image generation and transcription, all through one [Suprsonic](https://suprsonic.ai) API key.

## Install

1. In Open WebUI, open **Workspace > Tools > + (Create)**, paste the contents of [`suprsonic_tool.py`](suprsonic_tool.py) and save. (Or import it from the Open WebUI community site.)
2. Open the tool's **Valves** and paste a Suprsonic API key (`omk_...`) as `SUPRSONIC_API_KEY`. Each user can also set their own key in the tool's user valves.
3. Enable the tool for a model or in a chat.

Get a key with 25 free credits at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=openwebui&utm_medium=github&utm_campaign=readme). Credits are bought once, with no subscription, and never expire: [$9 for 500](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=openwebui&utm_medium=github&utm_campaign=readme), [$25 for 2,000](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=openwebui&utm_medium=github&utm_campaign=readme). A failed call costs nothing.

## Tools

| Method | What it does |
|---|---|
| `web_search` | Google web, News, Scholar, Shopping, Maps or reviews, or a written answer with citations |
| `google_maps_places` | Places on Google Maps with address, rating, phone, website, hours and ids |
| `google_maps_reviews` | One place's Google reviews |
| `scrape_page` | A page as clean Markdown (fast, JavaScript-rendered or anti-bot) |
| `screenshot_page` | A rendered screenshot of a page |
| `research_topic` | A research report from many sources |
| `enrich_company` | A company's firmographics from its domain |
| `find_work_email` | A person's work email from name and company domain |
| `verify_email` | Whether an address takes mail |
| `validate_phone` | Whether a number is valid, its line type and carrier |
| `website_intel` | Tech stack, WHOIS, DNS, SSL and hosting of a domain |
| `generate_image` | An image from a prompt, attached to the chat |
| `transcribe_audio` | The transcript of an audio file or a YouTube link |

The file is generated from Suprsonic's API registry, so its arguments match the [API reference](https://suprsonic.ai/docs/api). Contact: support@suprsonic.ai.

## Usage terms

Suprsonic API calls and outputs may be used inside your own products, apps, agents, and client workflows. Reselling raw API access is not permitted.
