import os
from typing import Dict, Any
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./speech_ai.db"

    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"

    # Model Configuration
    WHISPER_MODEL: str = "base"
    TTS_MODEL: str = "tts_models/en/ljspeech/tacotron2-DDC"
    LLM_MODEL: str = "microsoft/DialoGPT-medium"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Audio Configuration
    AUDIO_SAMPLE_RATE: int = 16000
    AUDIO_CHANNELS: int = 1
    MAX_AUDIO_LENGTH: int = 300  # seconds

    # FFmpeg Configuration
    FFMPEG_PATH: str = "C:\\Users\\HP\\Downloads\\ffmpeg-7.1.1-essentials_build\\ffmpeg-7.1.1-essentials_build\\bin\\ffmpeg.exe"

    # Business Logic Configuration
    MAX_CONVERSATION_LENGTH: int = 50
    SESSION_TIMEOUT: int = 1800  # 30 minutes

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/speech_ai.log"

    # ✅ New way in Pydantic v2
    model_config = SettingsConfigDict(env_file=".env")

# Model configurations for different business types
BUSINESS_CONFIGS = {
    "lenskart": {
        "intents": ["appointment_booking", "feedback_collection", "product_inquiry", "complaint_handling"],
        "appointment_slots": ["9:00 AM", "10:00 AM", "11:00 AM", "2:00 PM", "3:00 PM", "4:00 PM"],
        "services": ["eye_checkup", "frame_selection", "lens_fitting", "repair_service"]
    },
    "clinic": {
        "intents": ["appointment_booking", "symptom_assessment", "prescription_inquiry", "insurance_verification"],
        "appointment_slots": ["9:00 AM", "10:30 AM", "12:00 PM", "2:30 PM", "4:00 PM"],
        "services": ["consultation", "diagnosis", "treatment", "follow_up"]
    },
    "auto_service": {
        "intents": ["service_booking", "problem_diagnosis", "cost_estimation", "warranty_inquiry"],
        "appointment_slots": ["8:00 AM", "10:00 AM", "1:00 PM", "3:00 PM", "5:00 PM"],
        "services": ["oil_change", "brake_service", "engine_diagnosis", "tire_service"]
    }
}

settings = Settings()
