"""Text-to-Speech Tool - Generate natural voice from text."""

import asyncio
import os
from datetime import datetime

import edge_tts
from tenacity import retry, stop_after_attempt, wait_fixed

from config.exceptions import ToolExecutionError
from config.logging_config import logger


class TextToSpeechTool:
    """Handles text-to-speech generation using Microsoft Edge TTS."""

    def __init__(self, voice: str = "en-US-AriaNeural"):
        self.voice = voice

    async def _generate_audio(self, text: str) -> bytes:
        """Generate audio bytes from text."""
        communicate = edge_tts.Communicate(text, self.voice)
        audio_data = b""

        async def audio_callback(compute_stream):
            nonlocal audio_data
            chunk = compute_stream.get_chunk()
            audio_data += chunk

        await communicate.on_mp3(audio_callback)
        return audio_data

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(1))
    def speak(self, text: str, output_path: str | None = None) -> str:
        """Generate speech from text using edge-tts.
        
        Args:
            text: The text to speak
            output_path: Optional path to save audio file
            
        Returns:
            Path to generated audio file
        """
        try:
            audio_data = asyncio.run(self._generate_audio(text))

            if not audio_data:
                raise ToolExecutionError("No audio data generated")

            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = os.path.join("outputs", f"voice_{timestamp}.mp3")

            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "wb") as audio_file:
                audio_file.write(audio_data)

            logger.info("Audio saved to %s", output_path)
            return output_path

        except Exception as e:
            logger.exception("Text-to-speech failed")
            raise ToolExecutionError(f"TTS failed: {str(e)}")

    def save_audio(self, text: str, output_path: str) -> str:
        """Save TTS audio to file."""
        return self.speak(text, output_path)


tts_tool = TextToSpeechTool()


def speak(text: str, output_path: str | None = None) -> str:
    """Generate speech from text."""
    return tts_tool.speak(text, output_path)


def save_audio(text: str, output_path: str) -> str:
    """Save TTS audio to file."""
    return tts_tool.save_audio(text, output_path)
