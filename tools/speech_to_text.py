"""Speech-to-Text Tool - Record microphone and convert speech to text."""

import os
import threading

import pyaudio
from faster_whisper import WhisperModel

from config.exceptions import ToolExecutionError
from config.logging_config import logger

# Global model instance (loaded lazily)
_model: WhisperModel | None = None
_model_lock = threading.Lock()

# Audio recording constants
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
RECORD_SECONDS = 5


def get_model() -> WhisperModel:
    """Get or load the Whisper model (lazy loading)."""
    global _model
    with _model_lock:
        if _model is None:
            logger.info("Loading Whisper model...")
            _model = WhisperModel("tiny", device="cpu", compute_type="int8")
            logger.info("Whisper model loaded")
        return _model


def record_and_transcribe(duration: int = 5) -> str:
    """Record microphone audio and transcribe to text.
    
    Args:
        duration: Recording duration in seconds.
        
    Returns:
        Transcribed text.
        
    Raises:
        ToolExecutionError: If recording or transcription fails.
    """
    try:
        audio = pyaudio.PyAudio()

        logger.info("Starting audio recording for %d seconds...", duration)

        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK
        )

        frames = []

        # Record audio
        for _ in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK)
            frames.append(data)

        stream.stop_stream()
        stream.close()
        audio.terminate()

        logger.info("Recording complete, transcribing...")

        # Transcribe using Whisper
        model = get_model()

        # Save raw audio temporarily for Whisper
        import tempfile
        import wave
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wf = wave.open(tmp.name, 'wb')
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(audio.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(frames))
            wf.close()

            # Transcribe
            segments, _ = model.transcribe(tmp.name)
            text = ''.join([segment.text for segment in segments])

            # Cleanup
            os.unlink(tmp.name)

        logger.info("Transcription complete: %d chars", len(text))
        return text.strip()

    except Exception as e:
        logger.exception("Speech-to-text failed")
        raise ToolExecutionError(f"Failed to transcribe audio: {str(e)}")


def transcribe_file(audio_path: str) -> str:
    """Transcribe audio file to text.
    
    Args:
        audio_path: Path to audio file.
        
    Returns:
        Transcribed text.
    """
    try:
        model = get_model()
        segments, _ = model.transcribe(audio_path)
        text = ''.join([segment.text for segment in segments])
        logger.info("Transcribed file %s: %d chars", audio_path, len(text))
        return text.strip()
    except Exception as e:
        logger.exception("File transcription failed")
        raise ToolExecutionError(f"Failed to transcribe {audio_path}: {str(e)}")
