"""
title: Suprsonic Transcripts
author: suprsonic
author_url: https://suprsonic.ai/integrations?utm_source=openwebui&utm_medium=tool
version: 0.2.2
license: MIT
description: The transcript of a video from its link, for your model to summarize, quote or answer from: YouTube, TikTok, Instagram reels, Facebook, X and other sites, and audio files. YouTube's own captions for 1 credit, or the sound itself transcribed, so videos without captions work too. Suprsonic asks YouTube, so your server never does. Also writes SRT and VTT subtitles. Pay per call in credits, no subscription.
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

    async def youtube_captions(self, url: str, captions: str = "original", caption_times: bool = False, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Read a YouTube video's own captions from its link: the whole text of what is said, usually within ten seconds and for 1 credit, whatever the length. Use it first whenever the user gives a YouTube link and asks for a summary, a transcript, a quote or anything about what is said. The words are in captions.transcript. When captions is null, captions_note says which languages the video has: ask again with one of those, or, when it has none, transcribe the sound instead.

        :param url: The YouTube video's link.
        :param captions: The language of the captions, as a code such as en or pt-BR, or original for the language the video is spoken in.
        :param caption_times: True to also get every line with its start and end in seconds, for a quote with its time or a link to a moment.
        """
        return await self._call('POST', '/v1/video/info', {'url': url, 'captions': captions, 'caption_times': caption_times}, __user__, __event_emitter__)

    async def get_transcript(self, audio_url: str, language: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Get what is said in a video from its link (YouTube, TikTok, Instagram, Facebook, X and other sites), or in an audio or video file, with speakers and times. Use it whenever the user gives such a link and asks for a summary, a transcript, a quote or anything about what is said; for a YouTube link youtube_captions is faster and cheaper. It listens to the sound, so a video without captions works too, and it says who is speaking.

        :param audio_url: URL to an audio or video file, or the link of a page that shows a video (YouTube and most other sites), of a podcast episode on Apple Podcasts or Spotify, or of a file shared from Google Drive or Dropbox. A file of your own gets one from POST /v1/files (free, with your API key).
        :param language: Language spoken, as a code such as en or pt-BR. Left out, it is recognized.
        """
        return await self._call('POST', '/v1/audio/transcribe', {'audio_url': audio_url, 'language': language}, __user__, __event_emitter__)

    async def get_subtitles(self, audio_url: str, format: str = "srt", language: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Write the subtitle file of a video from its link, or of an audio or video file: every line with its times, as SRT or VTT. Use it when the user wants captions or a subtitle file, and give them subtitle_content in a code block.

        :param audio_url: URL to an audio or video file, or the link of a page that shows a video (YouTube and most other sites), of a podcast episode on Apple Podcasts or Spotify, or of a file shared from Google Drive or Dropbox. A file of your own gets one from POST /v1/files (free, with your API key).
        :param format: Subtitle format. One of: srt, vtt.
        :param language: Language spoken, as a code such as en or pt-BR. Left out, it is recognized.
        """
        return await self._call('POST', '/v1/subtitles/generate', {'audio_url': audio_url, 'format': format, 'language': language}, __user__, __event_emitter__)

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
                        headers={"Authorization": f"Bearer {key}", "User-Agent": "suprsonic-openwebui-transcript-tool/0.2.2"},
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
