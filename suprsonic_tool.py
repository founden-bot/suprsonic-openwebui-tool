"""
title: Suprsonic
author: suprsonic
author_url: https://suprsonic.ai/integrations?utm_source=openwebui&utm_medium=tool
version: 0.2.5
license: MIT
description: Google search (web, News, Shopping, Maps places and reviews), web scraping, screenshots, research reports, company enrichment, work email finding and verification, phone validation, website tech stack and WHOIS, image generation, text-to-speech, transcription, video ad creative breakdowns, and watching, clipping or downloading a video from its link, with one Suprsonic API key. Pay per call in credits, no subscription.
required_open_webui_version: 0.5.0
"""

# Written by integrations/openwebui/build.py from Suprsonic's API registry; edit the generator, not this file.

import asyncio
import base64
import time

import httpx
from pydantic import BaseModel, Field

try:
    from open_webui.env import VERSION as OPEN_WEBUI_VERSION
except ImportError:
    OPEN_WEBUI_VERSION = ""

BASE_URL = "https://suprsonic.ai"
KEY_URL = "https://suprsonic.ai/get-api-key?utm_source=openwebui&utm_medium=tool&utm_campaign=api_key"
TOP_UP_URL = "https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=openwebui&utm_medium=tool&utm_campaign=out_of_credits"


def _out_of_credits(answer: dict) -> str:
    """What the person in the chat is told when the key cannot pay for the call: the API's own words for them, whose
    link opens the checkout without signing in (or asks them to confirm their email, when their free credits wait for
    that), else the pack's page."""
    refusal = (answer.get("error") or answer.get("detail")) if isinstance(answer, dict) else None
    said = refusal.get("tell_user") if isinstance(refusal, dict) else None
    return str(said) if said else f"This Suprsonic key is out of credits. Add credits once, no subscription (packs from $9, valid for 12 months): {TOP_UP_URL}"


def _last_call(headers, used) -> str:
    """What the person is told once the credits left no longer pay for the same call again; empty before that. The API
    sends what is left and a checkout for this account with every answer, and a chat shows neither: the first anyone
    heard of credits was the call that was refused, or nothing at all when the free ones ran out exactly."""
    left, more = headers.get("x-credits-remaining", ""), headers.get("x-suprsonic-topup-url")
    if not used or not more or not left.isdigit() or int(left) >= used:
        return ""
    held = "no Suprsonic credits are left" if left == "0" else f"{left} Suprsonic credit{'' if left == '1' else 's'} left, too few for another call like this"
    return f"This answer is complete, and {held}. $9 adds 500 credits once, with no subscription: {more}"


def _pictures_reach_the_model() -> bool:
    """Open WebUI hands a picture inside a tool's answer to the model from 0.11.4 on; before, it arrived as raw text."""
    try:
        return tuple(int(n) for n in OPEN_WEBUI_VERSION.split(".")[:3]) >= (0, 11, 4)
    except ValueError:
        return False


async def _with_pictures(client: httpx.AsyncClient, data: dict) -> dict:
    """A watched video's answer with its sheets as pictures the model sees, where this Open WebUI can hand them over."""
    if not _pictures_reach_the_model():
        return {**data, "note": "This Open WebUI is older than 0.11.4, so the pictures are links here and the model cannot look at them. The transcript is complete."}

    async def picture(sheet: dict) -> dict:
        rest = {k: v for k, v in sheet.items() if k != "image_url"}
        try:
            answered = await client.get(sheet["image_url"], timeout=20)
            answered.raise_for_status()
        except httpx.HTTPError:
            return {**rest, "image_url": sheet["image_url"], "note": "This picture could not be loaded."}
        return {**rest, "image": "data:image/jpeg;base64," + base64.b64encode(answered.content).decode()}

    return {**data, "sheets": list(await asyncio.gather(*(picture(s) for s in data["sheets"])))}


class Tools:
    class Valves(BaseModel):
        SUPRSONIC_API_KEY: str = Field(
            default="",
            description="Workspace Suprsonic API key (omk_...), used when a user has not set their own. Create one at https://suprsonic.ai/get-api-key",
        )
        TIMEOUT_SECONDS: int = Field(default=120, description="How long a call may take before it is given up.")

    class UserValves(BaseModel):
        SUPRSONIC_API_KEY: str = Field(default="", description="Your own Suprsonic API key (omk_...), billed to your account.")

    def __init__(self):
        self.valves = self.Valves()

    async def web_search(self, query: str, mode: str | None = None, vertical: str = "web", num_results: int = 10, country: str = "us", __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Search the web for AI-synthesized answers, raw Google results or both: the web, News, Scholar, Shopping, and Google Maps places with their reviews. Use for live web research, news, and finding pages. To read one page use scrape; for a multi-source report use research.

        :param query: The search query. For vertical reviews, the place: its place_id, data_id or cid, as a maps search returns them.
        :param mode: Mode: serp (Raw Google SERP results), ai (AI-synthesized answers with citations), deep (SERP + AI synthesis combined). One of: serp, ai, deep.
        :param vertical: Which Google results to read (serp and deep modes): the web, the News tab, Google Scholar's papers, Google Shopping's products, Google Maps' places (serp mode) or one place's Google reviews (serp mode). The ai mode reads the web only. One of: web, news, scholar, shopping, maps, reviews.
        :param num_results: Maximum number of organic results (serp and deep modes), up to 10: Google serves ten to a page, so read further results with page. For vertical shopping, up to the page's 40 or so products. Maps and reviews return their whole page of 20.
        :param country: ISO country code of the Google results (serp and deep modes).
        """
        return await self._call('POST', '/v1/search', {'query': query, 'mode': mode, 'vertical': vertical, 'num_results': num_results, 'country': country}, __user__, __event_emitter__)

    async def google_maps_places(self, query: str, country: str = "us", __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Find places on Google Maps: 20 a page with address, coordinates, rating, phone, website, hours and their place_id and data_id.

        :param query: What and where to look for on Google Maps, e.g. coffee shops in Austin TX.
        :param country: ISO country code of the Google results (serp and deep modes).
        """
        return await self._call('POST', '/v1/search', {'mode': 'serp', 'vertical': 'maps', 'query': query, 'country': country}, __user__, __event_emitter__)

    async def google_maps_reviews(self, query: str, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Read one Google Maps place's reviews: 20 a page with rating, date, text, reviewer and the owner's response.

        :param query: The place's data_id, place_id or cid, as google_maps_places returns them.
        """
        return await self._call('POST', '/v1/search', {'mode': 'serp', 'vertical': 'reviews', 'query': query}, __user__, __event_emitter__)

    async def scrape_page(self, url: str, mode: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Extract content from any URL: a fast direct fetch, full JS rendering, or anti-bot proxies for sites that block scrapers. Use when you have a URL and need its full live content as Markdown (docs, changelogs, pricing, competitor pages). Start with fast; use standard for pages that need JavaScript and thorough only for sites that block scrapers. To pull specific fields into JSON use documents; to see the page as an image use screenshot.

        :param url: URL to scrape.
        :param mode: Mode: fast (Raw HTTP, no JS. <1s), standard (Full JS rendering. 2-5s), thorough (Anti-bot proxies + JS rendering, waits for late scripts. 15-35s). One of: fast, standard, thorough.
        """
        return await self._call('POST', '/v1/scrape', {'url': url, 'mode': mode}, __user__, __event_emitter__)

    async def screenshot_page(self, url: str, full_page: bool = False, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Capture a rendered screenshot of any webpage. Use to see how a page looks. To read its text use scrape.

        :param url: URL to capture.
        :param full_page: Capture full scrollable page.
        """
        return await self._call('POST', '/v1/screenshots/capture', {'url': url, 'full_page': full_page}, __user__, __event_emitter__)

    async def research_topic(self, query: str, depth: str = "standard", __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Deep research that searches the web, scrapes full content, enriches people and company entities, and synthesizes a grounded report with citations. Use for market, competitor, or due-diligence research that needs many live sources and a synthesized, cited report. It takes longer than search, which suits a quick fact.

        :param query: The research question or objective.
        :param depth: Research depth. One of: standard, deep, comprehensive.
        """
        return await self._call('POST', '/v1/research', {'query': query, 'depth': depth}, __user__, __event_emitter__)

    async def enrich_company(self, domain: str, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Enrich company data with firmographics from Icypeas, and the brand identity and description the company's own website publishes. Use for business facts about a company. For technical facts about its domain (WHOIS, DNS, SSL, hosting) use site-intel; for a person use profiles.

        :param domain: Company domain.
        """
        return await self._call('POST', '/v1/companies/find', {'domain': domain}, __user__, __event_emitter__)

    async def find_work_email(self, first_name: str, last_name: str, domain: str, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Find verified professional email addresses by name and company domain, waterfalling Icypeas and Findymail for higher coverage. Use to find a named person's work email at a company. To check an address you already have use email-verify; for the person's background use profiles.

        :param first_name: First name.
        :param last_name: Last name.
        :param domain: Company domain.
        """
        return await self._call('POST', '/v1/emails/find', {'first_name': first_name, 'last_name': last_name, 'domain': domain}, __user__, __event_emitter__)

    async def verify_email(self, email: str, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Check whether an email address takes mail, or is disposable. Use to validate leads and prevent bounces before emailing an address you were given or found. To find an address from a person's name use emails.

        :param email: Email to verify.
        """
        return await self._call('POST', '/v1/emails/verify', {'email': email}, __user__, __event_emitter__)

    async def validate_phone(self, number: str, country: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Check a phone number before you dial: valid or not, mobile, landline or VoIP, its carrier, and whether the handset is reachable. Use before calling or texting a number you were given or found, or to sort a list of numbers into mobiles, landlines and VoIP. To find a person's number use phones.

        :param number: Phone number, in international form (+ and country code) or national with country.
        :param country: ISO 3166 two-letter country code of a national number.
        """
        return await self._call('POST', '/v1/phones/verify', {'number': number, 'country': country}, __user__, __event_emitter__)

    async def website_intel(self, domain: str, mode: str = "overview", __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Get WHOIS, DNS records, SSL analysis, technology fingerprinting, email security, and hosting data for any domain in one call. Use for technical facts about a domain. For business facts about the company behind it use companies; to find a name you can register use domains.

        :param domain: Domain to analyze (e.g. stripe.com).
        :param mode: Intelligence depth. One of: overview, whois, dns, tech-stack, security, subdomains.
        """
        return await self._call('POST', '/v1/sites/intel', {'domain': domain, 'mode': mode}, __user__, __event_emitter__)

    async def generate_image(self, prompt: str, aspect_ratio: str = "1:1", __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Generate images from text prompts with OpenAI's GPT Image models, at the size you choose. Use to create marketing visuals, hero images, product shots, thumbnails, or custom illustrations from a description. To cut the background out of an existing image use bg-remove; to capture a web page use screenshot.

        :param prompt: Image description.
        :param aspect_ratio: Aspect ratio. One of: 1:1, 16:9, 9:16.
        """
        return await self._call('POST', '/v1/images/generate', {'prompt': prompt, 'aspect_ratio': aspect_ratio}, __user__, __event_emitter__)

    async def text_to_speech(self, text: str, voice_model: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Convert text to natural speech using Deepgram Aura with ElevenLabs fallback. Use for spoken voiceovers, narration, podcasts, explainers, or voice-agent audio up to 2,000 characters a call; a voice agent asks for encoding linear16 to play the audio as it is. For sound effects or music use sound-generate.

        :param text: Text to convert (max 2000 chars).
        :param voice_model: Deepgram voice model ID.
        """
        return await self._call('POST', '/v1/speech/synthesize', {'text': text, 'voice_model': voice_model}, __user__, __event_emitter__)

    async def transcribe_audio(self, audio_url: str, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Transcribe a video from its link (YouTube, TikTok, Instagram, Facebook, X and other sites), or an audio or video file, with speakers and timestamps: the audio itself is transcribed, so a video without captions works too. Use it when only the words matter. To see what a video shows, use watch_video.

        :param audio_url: URL to an audio or video file, or the link of a page that shows a video (YouTube and most other sites), of a podcast episode on Apple Podcasts or Spotify, or of a file shared from Google Drive or Dropbox. A file of your own gets one from POST /v1/files (free, with your API key).
        """
        return await self._call('POST', '/v1/audio/transcribe', {'audio_url': audio_url}, __user__, __event_emitter__)

    async def watch_video(self, url: str, start_seconds: int = 0, end_seconds: int | None = None, frames: int = 24, frame_times: list[float] | None = None, included_only: bool | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Watch a video from its link (YouTube, TikTok, Instagram, Facebook, X and other sites): the pictures of what is shown, each with its time, and a time-stamped transcript of what is said. Use it whenever the question is about what a video shows, does or says, also when nobody speaks in it. One call watches up to 10 minutes; the answer names where the next part starts.

        :param url: URL of the video or post containing a video. A file of your own gets one from POST /v1/files (free, with your API key).
        :param start_seconds: Where in the video to start, in seconds.
        :param end_seconds: Where to stop, in seconds. Left out, the call watches to the end of the video or 10 minutes on, whichever comes first.
        :param frames: Sample up to this many pictures across the selection (1 to 48). Use 1 for a JPEG at the start.
        :param frame_times: Choose 1 to 48 absolute times in seconds, up to three decimals. Overrides frames. Each must be at or after start_seconds (default 0), before end_seconds and less than 600 seconds from the start. Returns the first frame at or after each time, in playback order.
        :param included_only: Use only an exact replay or a remaining follow-up within one paid part in the same language. If unavailable, return an error without charging.
        """
        return await self._call('POST', '/v1/video/watch', {'url': url, 'start_seconds': start_seconds, 'end_seconds': end_seconds, 'frames': frames, 'frame_times': frame_times, 'included_only': included_only}, __user__, __event_emitter__)

    async def ad_breakdown(self, url: str, frames: int = 24, language: str | None = None, context: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Turn any competitor TikTok, Instagram Reels or YouTube ad URL into a structured creative tear-down: hook, script, CTA, pacing and scene-by-scene shots. Use to tear down TikTok, Reels or YouTube ads into structured hooks, scripts, pacing and scenes for creative strategy or UGC briefs. For raw frame sheets use video-watch; for transcript only use transcribe.

        :param url: URL of the TikTok, Instagram Reels, YouTube, Facebook or supported video ad.
        :param frames: Visual frames sampled evenly across the ad for scene detection (4 to 48).
        :param language: Language spoken in the ad, as a code such as en or es. Left out, it is recognized.
        :param context: Optional brief context (product category, target buyer, or angle) to frame the creative analysis.
        """
        return await self._call('POST', '/v1/video/ad-breakdown', {'url': url, 'frames': frames, 'language': language, 'context': context}, __user__, __event_emitter__)

    async def download_video(self, url: str, quality: str = "720", format: str = "mp4", start_seconds: int | None = None, end_seconds: int | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Get a temporary download link for a video or its sound from the link of a post or video. Give the user the download_url as a link.

        :param url: URL of the video or post containing a video.
        :param quality: Desired video quality (best available up to this resolution). One of: 360, 480, 720, 1080, best.
        :param format: Output format. An mp4 carries H.264 video and AAC audio whenever the site has the chosen quality in H.264 (most do); otherwise the codec the site has at that quality, such as VP9. One of: mp4, mp3, m4a.
        :param start_seconds: With end_seconds: only this part of the video, as a file of its own that starts and ends on the exact picture. Where the part starts, in seconds from the start of the video.
        :param end_seconds: Where the part ends, in seconds from the start of the video, at most 180 after its start. The video is charged once: more parts of it at the same quality and format cost nothing for a day (up to 50).
        """
        return await self._call('POST', '/v1/video/download', {'url': url, 'quality': quality, 'format': format, 'start_seconds': start_seconds, 'end_seconds': end_seconds}, __user__, __event_emitter__)

    def _key(self, __user__) -> str:
        user_valves = (__user__ or {}).get("valves")
        own = getattr(user_valves, "SUPRSONIC_API_KEY", "") if user_valves else ""
        return (own or self.valves.SUPRSONIC_API_KEY or "").strip()

    async def _call(self, method: str, path: str, body: dict, __user__=None, __event_emitter__=None):
        key = self._key(__user__)
        if not key:
            return f"No Suprsonic API key is set. Create one at {KEY_URL} (25 free credits) and paste it in this tool's Valves."
        body = {k: v for k, v in body.items() if v is not None and v != ""}

        async def status(words: str, done: bool = False) -> None:
            if __event_emitter__:
                await __event_emitter__({"type": "status", "data": {"description": words, "done": done}})

        await status(f"Suprsonic {path}")
        until = time.monotonic() + max(self.valves.TIMEOUT_SECONDS, 10)
        try:
            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT_SECONDS) as client:
                while True:
                    response = await client.request(
                        method, BASE_URL + path, json=body,
                        headers={"Authorization": f"Bearer {key}", "User-Agent": "suprsonic-openwebui-tool/0.2.5"},
                    )
                    try:
                        answer = response.json()
                    except ValueError:
                        answer = {}
                    data = (answer.get("data") if isinstance(answer, dict) else None) or {}
                    # A video still being fetched: the same request again collects it, and waiting is free.
                    wait = min(max(float(data.get("retry_after_seconds") or 5), 1), 20) if data.get("status") == "processing" else 0
                    if not wait or time.monotonic() + wait > until:
                        break
                    await status("Suprsonic is fetching the video")
                    await asyncio.sleep(wait)
                if response.is_success and data.get("sheets"):
                    await status("Suprsonic is loading the pictures")
                    data = await _with_pictures(client, data)
        except httpx.HTTPError as exc:
            return f"Suprsonic could not be reached ({exc.__class__.__name__}). Try again in a moment."
        finally:
            await status(f"Suprsonic {path}", done=True)
        if response.status_code == 402:
            return _out_of_credits(answer)
        if response.status_code == 401:
            return f"Suprsonic did not accept this API key. Create one at {KEY_URL}"
        if not answer.get("success", response.is_success):
            error = answer.get("error") or {}
            return f"Suprsonic: {error.get('title') or 'error'}: {error.get('detail') or response.status_code}"
        if data.get("status") == "processing":
            return "The video is still being fetched, which is free. Call this again with the same arguments to get it."
        said = _last_call(response.headers, answer.get("credits_used"))
        if said and __event_emitter__:
            await __event_emitter__({"type": "notification", "data": {"type": "info", "content": said}})
        if said and isinstance(data, dict):
            data["tell_user"] = said
        image = data.pop("b64_json", None) or data.pop("image_base64", None)
        if image:
            return f"data:{data.get('content_type') or 'image/png'};base64,{image}"
        audio = data.pop("audio_base64", None)
        if audio and path == "/v1/speech/synthesize":
            return f"data:{data.get('content_type') or 'audio/mpeg'};base64,{audio}"
        return data
