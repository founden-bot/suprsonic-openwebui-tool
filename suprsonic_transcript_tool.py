"""
title: Suprsonic Transcripts
author: suprsonic
author_url: https://suprsonic.ai/integrations?utm_source=openwebui&utm_medium=tool
version: 0.1.0
license: MIT
description: The transcript of a video from its link, for your model to summarize, quote or answer from: YouTube, TikTok, Instagram reels, Facebook, X and other sites, and audio files. The sound itself is transcribed on Suprsonic's side, so videos without captions work and your server never talks to YouTube. Also writes SRT and VTT subtitles. Pay per call in credits, no subscription.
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

    async def get_transcript(self, audio_url: str, language: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Get what is said in a video from its link (YouTube, TikTok, Instagram, Facebook, X and other sites), or in an audio or video file, with speakers and times. Use it whenever the user gives such a link and asks for a summary, a transcript, a quote or anything about what is said. It listens to the sound, so a video without captions works too.

        :param audio_url: URL to an audio or video file, or the link of a page that shows a video (YouTube and most other sites).
        :param language: Language spoken, as a code such as en or pt-BR. Left out, it is recognized.
        """
        return await self._call('POST', '/v1/audio/transcribe', {'audio_url': audio_url, 'language': language}, __user__, __event_emitter__)

    async def get_subtitles(self, audio_url: str, format: str = "srt", language: str | None = None, __user__: dict | None = None, __event_emitter__=None) -> str | dict:
        """
        Write the subtitle file of a video from its link, or of an audio or video file: every line with its times, as SRT or VTT. Use it when the user wants captions or a subtitle file, and give them subtitle_content in a code block.

        :param audio_url: URL to an audio or video file, or the link of a page that shows a video (YouTube and most other sites).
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
                        headers={"Authorization": f"Bearer {key}", "User-Agent": "suprsonic-openwebui-transcript-tool/0.1.0"},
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
            return f"This Suprsonic key is out of credits. Add credits once, no subscription (packs from $9, they never expire): {TOP_UP_URL}"
        if response.status_code == 401:
            return f"Suprsonic did not accept this API key. Create one at {KEY_URL}"
        if not answer.get("success", response.is_success):
            error = answer.get("error") or {}
            return f"Suprsonic: {error.get('title') or 'error'}: {error.get('detail') or response.status_code}"
        if data.get("status") == "processing":
            return "The video is still being fetched, which is free. Call this again with the same arguments to get it."
        image = data.pop("b64_json", None) or data.pop("image_base64", None)
        if image:
            return f"data:{data.get('content_type') or 'image/png'};base64,{image}"
        data.pop("audio_base64", None)
        return data
