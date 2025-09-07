import whisper
import torch
import torchaudio
import numpy as np
from TTS.api import TTS
from pydub import AudioSegment
from io import BytesIO
import librosa
import tempfile
import os
from typing import Optional, Tuple
import logging
from config.config import settings
import traceback

# ✅ Set FFmpeg path if provided
if hasattr(settings, "FFMPEG_PATH") and settings.FFMPEG_PATH:
    AudioSegment.converter = settings.FFMPEG_PATH
    print(f"✅ FFmpeg path set to: {AudioSegment.converter}")
else:
    print("⚠️ FFMPEG_PATH not set in settings. Pydub may fail to load audio.")

logger = logging.getLogger(__name__)

class SpeechToText:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.WHISPER_MODEL
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            self.model = whisper.load_model(self.model_name)
            logger.info(f"Whisper model {self.model_name} loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            traceback.print_exc()
            raise
    
    def transcribe(self, audio_data: bytes) -> Tuple[str, float]:
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
                temp_file.write(audio_data)
                temp_path = temp_file.name
            
            result = self.model.transcribe(temp_path)
            os.unlink(temp_path)

            text = result["text"].strip()
            confidence = np.mean([
                segment.get("confidence", 0.8)
                for segment in result.get("segments", [{"confidence": 0.8}])
            ])
            
            return text, confidence
        except Exception as e:
            logger.error(f"Speech transcription failed: {e}")
            traceback.print_exc()
            return "", 0.0

class TextToSpeech:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.TTS_MODEL
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            self.model = TTS(model_name=self.model_name)
            logger.info(f"TTS model {self.model_name} loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load TTS model: {e}")
            traceback.print_exc()
            self.model = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")
    
    def synthesize(self, text: str) -> bytes:
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
                temp_path = temp_file.name
            
            self.model.tts_to_file(text=text, file_path=temp_path)

            with open(temp_path, "rb") as f:
                audio_data = f.read()
            
            os.unlink(temp_path)
            return audio_data
        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            traceback.print_exc()
            return b""

    def synthesize_with_emotion(self, text: str, emotion: str = "neutral") -> bytes:
        try:
            return self.synthesize(text)
        except Exception as e:
            logger.error(f"Emotional TTS failed: {e}")
            traceback.print_exc()
            return self.synthesize(text)
    
    def __del__(self):
        """Cleanup TTS resources"""
        try:
            cleanup_gpu_memory()
        except:
            pass

class AudioProcessor:
    @staticmethod
    def convert_to_wav(audio_data: bytes, sample_rate: int = None) -> bytes:
        try:
            sample_rate = sample_rate or settings.AUDIO_SAMPLE_RATE
            audio = AudioSegment.from_file(BytesIO(audio_data))
            audio = audio.set_channels(1)
            audio = audio.set_frame_rate(sample_rate)

            output_buffer = BytesIO()
            audio.export(output_buffer, format="wav")
            return output_buffer.getvalue()
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            traceback.print_exc()
            return audio_data

    @staticmethod
    def normalize_audio(audio_data: bytes) -> bytes:
        try:
            audio = AudioSegment.from_file(BytesIO(audio_data))
            audio = audio.normalize()

            output_buffer = BytesIO()
            audio.export(output_buffer, format="wav")
            return output_buffer.getvalue()
        except Exception as e:
            logger.error(f"Audio normalization failed: {e}")
            traceback.print_exc()
            return audio_data

    @staticmethod
    def detect_silence(audio_data: bytes, silence_threshold: int = -40) -> bool:
        try:
            audio = AudioSegment.from_file(BytesIO(audio_data))
            return audio.dBFS < silence_threshold
        except Exception as e:
            logger.error(f"Silence detection failed: {e}")
            traceback.print_exc()
            return False

    @staticmethod
    def get_audio_duration(audio_data: bytes) -> float:
        try:
            audio = AudioSegment.from_file(BytesIO(audio_data))
            return len(audio) / 1000.0
        except Exception as e:
            logger.error(f"Duration calculation failed: {e}")
            traceback.print_exc()
            return 0.0

class SpeechPipeline:
    def __init__(self):
        self.stt = SpeechToText()
        self.tts = TextToSpeech()
        self.audio_processor = AudioProcessor()
    
    def process_audio_input(self, audio_data: bytes) -> Tuple[str, float]:
        try:
            processed_audio = self.audio_processor.convert_to_wav(audio_data)
            processed_audio = self.audio_processor.normalize_audio(processed_audio)

            if self.audio_processor.detect_silence(processed_audio):
                return "", 0.0
            
            text, confidence = self.stt.transcribe(processed_audio)
            return text, confidence
        except Exception as e:
            logger.error(f"Audio processing pipeline failed: {e}")
            traceback.print_exc()
            return "", 0.0

    def generate_audio_response(self, text: str) -> bytes:
        try:
            return self.tts.synthesize(text)
        except Exception as e:
            logger.error(f"Audio response generation failed: {e}")
            traceback.print_exc()
            return b""
