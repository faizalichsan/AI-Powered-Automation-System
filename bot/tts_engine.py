"""
Text-to-Speech Engine
Supports Coqui TTS (high quality) and pyttsx3 (offline fallback)
"""
import os
import tempfile
from typing import Optional
from config.config import Config

class TTSEngine:
    def __init__(self, engine: str = None):
        """
        Initialize TTS engine
        
        Args:
            engine: 'coqui' or 'pyttsx3', defaults to Config.VOICE_ENGINE
        """
        self.engine_type = engine or Config.VOICE_ENGINE
        self.engine = None
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize the selected TTS engine"""
        if self.engine_type == 'coqui':
            try:
                from TTS.api import TTS
                # Use Indonesian model if available
                model_name = "tts_models/multilingual/multi-dataset/xtts_v2"
                self.engine = TTS(model_name)
                self.engine_type = 'coqui'
                print("✅ Coqui TTS initialized")
            except Exception as e:
                print(f"⚠️  Coqui TTS failed to initialize: {e}")
                print("🔄 Falling back to pyttsx3...")
                self._initialize_pyttsx3()
        else:
            self._initialize_pyttsx3()
    
    def _initialize_pyttsx3(self):
        """Initialize pyttsx3 as fallback"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine_type = 'pyttsx3'
            
            # Configure voice
            voices = self.engine.getProperty('voices')
            # Try to find Indonesian or female voice
            for voice in voices:
                if 'indonesia' in voice.name.lower() or 'female' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            
            # Set rate and volume
            self.engine.setProperty('rate', 150)  # Speed
            self.engine.setProperty('volume', 0.9)  # Volume
            
            print("✅ pyttsx3 TTS initialized")
        except Exception as e:
            print(f"❌ Failed to initialize pyttsx3: {e}")
            raise Exception("No TTS engine available")
    
    def generate_speech(self, text: str, output_path: str, 
                       language: str = None, speed: float = None) -> str:
        """
        Generate speech from text
        
        Args:
            text: Text to convert to speech
            output_path: Path to save audio file
            language: Language code (e.g., 'id' for Indonesian)
            speed: Speech speed multiplier (default from config)
            
        Returns:
            str: Path to generated audio file
        """
        language = language or Config.DEFAULT_VOICE_LANGUAGE
        speed = speed or Config.DEFAULT_VOICE_SPEED
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if self.engine_type == 'coqui':
            return self._generate_with_coqui(text, output_path, language, speed)
        else:
            return self._generate_with_pyttsx3(text, output_path, speed)
    
    def _generate_with_coqui(self, text: str, output_path: str, 
                             language: str, speed: float) -> str:
        """Generate speech using Coqui TTS"""
        try:
            # Coqui TTS generation
            self.engine.tts_to_file(
                text=text,
                file_path=output_path,
                language=language,
                speed=speed
            )
            
            print(f"✅ Audio generated with Coqui TTS: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"⚠️  Coqui TTS failed: {e}, trying pyttsx3...")
            self._initialize_pyttsx3()
            return self._generate_with_pyttsx3(text, output_path, speed)
    
    def _generate_with_pyttsx3(self, text: str, output_path: str, speed: float) -> str:
        """Generate speech using pyttsx3"""
        try:
            # Adjust rate based on speed
            base_rate = 150
            adjusted_rate = int(base_rate * speed)
            self.engine.setProperty('rate', adjusted_rate)
            
            # Save to file
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            
            print(f"✅ Audio generated with pyttsx3: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ pyttsx3 generation failed: {e}")
            raise Exception(f"TTS generation failed: {e}")
    
    def estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration from text
        
        Args:
            text: Input text
            
        Returns:
            float: Estimated duration in seconds
        """
        word_count = len(text.split())
        duration = word_count / Config.WORDS_PER_SECOND
        return round(duration, 1)
    
    def get_audio_info(self, audio_path: str) -> dict:
        """
        Get audio file information
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            dict: {duration, sample_rate, channels}
        """
        try:
            from moviepy.editor import AudioFileClip
            
            audio = AudioFileClip(audio_path)
            info = {
                'duration': audio.duration,
                'fps': audio.fps,
                'nchannels': audio.nchannels
            }
            audio.close()
            
            return info
        except Exception as e:
            print(f"⚠️  Could not get audio info: {e}")
            return {
                'duration': self.estimate_duration(""),
                'fps': 44100,
                'nchannels': 2
            }
    
    def normalize_audio(self, audio_path: str, output_path: str = None) -> str:
        """
        Normalize audio volume
        
        Args:
            audio_path: Input audio path
            output_path: Output audio path (optional)
            
        Returns:
            str: Path to normalized audio
        """
        try:
            from moviepy.editor import AudioFileClip
            
            output_path = output_path or audio_path
            
            audio = AudioFileClip(audio_path)
            
            # Normalize volume (simple method)
            # For more advanced normalization, use pydub or ffmpeg
            normalized_audio = audio.volumex(1.2)  # Increase volume by 20%
            
            normalized_audio.write_audiofile(output_path, logger=None)
            
            audio.close()
            normalized_audio.close()
            
            print(f"✅ Audio normalized: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"⚠️  Audio normalization failed: {e}")
            return audio_path  # Return original if normalization fails


# Singleton instance
_tts_engine = None

def get_tts_engine(engine: str = None) -> TTSEngine:
    """Get TTSEngine singleton"""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = TTSEngine(engine)
    return _tts_engine
