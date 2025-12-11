"""
AI Content Generator using Google Gemini API
Generates content ideas and scripts for YouTube Shorts
"""
import os
import json
import random
from typing import Dict, List, Optional
import google.generativeai as genai
from config.config import Config
from database.db import get_db

class ContentGenerator:
    def __init__(self):
        """Initialize content generator with Gemini API"""
        if Config.GEMINI_API_KEY:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
            self.ai_enabled = True
            print("✅ Gemini AI initialized")
        else:
            self.ai_enabled = False
            print("⚠️  Gemini API key not found, using template-based generation")
        
        self.db = get_db()
    
    def generate_content_idea(self, niche_id: int) -> Dict[str, str]:
        """
        Generate a content idea for a specific niche
        
        Returns:
            dict: {idea, keywords}
        """
        niche = self.db.get_niche(niche_id)
        if not niche:
            raise ValueError(f"Niche ID {niche_id} not found")
        
        niche_name = niche['name']
        keywords_str = niche.get('keywords', '[]')
        
        try:
            keywords = json.loads(keywords_str) if keywords_str else []
        except:
            keywords = []
        
        if self.ai_enabled:
            try:
                return self._generate_with_ai(niche_name, keywords)
            except Exception as e:
                print(f"⚠️  AI generation failed: {e}, using template fallback")
                return self._generate_with_template(niche_name, keywords)
        else:
            return self._generate_with_template(niche_name, keywords)
    
    def _generate_with_ai(self, niche_name: str, keywords: List[str]) -> Dict[str, str]:
        """Generate content idea using Gemini AI"""
        
        keywords_text = ", ".join(keywords[:5]) if keywords else niche_name
        
        prompt = f"""Buat 1 ide konten YouTube Shorts yang menarik untuk niche "{niche_name}".

Keywords: {keywords_text}

PENTING:
- Konten harus viral, menarik, dan engaging
- Cocok untuk format vertical video (9:16)
- Durasi 15-60 detik
- Fokus pada hook yang kuat di 3 detik pertama
- Harus faktual dan bermanfaat

Format output JSON:
{{
    "idea": "Judul/ide konten yang catchy",
    "hook": "Kalimat pembuka yang menarik perhatian",
    "keywords": ["keyword1", "keyword2", "keyword3"]
}}

Berikan hanya JSON, tanpa penjelasan tambahan."""

        response = self.model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Extract JSON from response
        if '```json' in result_text:
            result_text = result_text.split('```json')[1].split('```')[0].strip()
        elif '```' in result_text:
            result_text = result_text.split('```')[1].split('```')[0].strip()
        
        result = json.loads(result_text)
        
        return {
            'idea': result.get('idea', 'Konten Menarik'),
            'hook': result.get('hook', ''),
            'keywords': json.dumps(result.get('keywords', keywords[:3]))
        }
    
    def _generate_with_template(self, niche_name: str, keywords: List[str]) -> Dict[str, str]:
        """Generate content idea using templates (fallback)"""
        
        # Template ideas by niche type
        templates = {
            'motivasi': [
                "5 Cara Mengubah Mindset untuk Sukses",
                "Rahasia Orang Sukses: Kebiasaan Pagi Hari",
                "Quote Motivasi yang Akan Mengubah Hidupmu",
                "Tips Produktif: Manajemen Waktu Efektif",
                "Mindset Millionaire: Cara Berpikir Orang Kaya"
            ],
            'kesehatan': [
                "5 Cara Mudah Hidup Lebih Sehat",
                "Manfaat Minum Air Putih yang Jarang Diketahui",
                "Tips Diet Sehat Tanpa Tersiksa",
                "Olahraga 10 Menit untuk Tubuh Ideal",
                "Makanan Super untuk Meningkatkan Imun"
            ],
            'fakta': [
                "Fakta Unik yang Belum Banyak Orang Tahu",
                "5 Fakta Mengejutkan Tentang Alam Semesta",
                "Hal Aneh yang Terjadi di Dunia",
                "Fakta Sains yang Akan Membuat Kamu Takjub",
                "Misteri yang Belum Terpecahkan"
            ],
            'default': [
                f"Tips Menarik Tentang {niche_name}",
                f"Hal yang Perlu Kamu Tahu Tentang {niche_name}",
                f"Rahasia {niche_name} yang Jarang Diketahui",
                f"Fakta Menarik: {niche_name}",
                f"Panduan Lengkap: {niche_name}"
            ]
        }
        
        # Select template based on niche
        niche_lower = niche_name.lower()
        selected_templates = templates.get('default', templates['default'])
        
        for key in templates:
            if key in niche_lower:
                selected_templates = templates[key]
                break
        
        idea = random.choice(selected_templates)
        
        # Generate catchy hook
        hooks = [
            "Kamu pasti belum tahu ini!",
            "Fakta yang bikin kamu tercengang!",
            "Rahasia yang jarang orang ketahui!",
            "Yuk kita bahas!",
            "Simak sampai habis!"
        ]
        
        return {
            'idea': idea,
            'hook': random.choice(hooks),
            'keywords': json.dumps(keywords[:3] if keywords else [niche_name])
        }
    
    def generate_script(self, idea: str, niche_id: int, duration: int = 30) -> Dict[str, str]:
        """
        Generate script for YouTube Shorts
        
        Args:
            idea: Content idea
            niche_id: Niche ID
            duration: Target duration in seconds
            
        Returns:
            dict: {script, estimated_duration, word_count}
        """
        niche = self.db.get_niche(niche_id)
        niche_name = niche['name'] if niche else 'General'
        
        # Calculate target word count (2.5 words per second)
        target_words = int(duration * Config.WORDS_PER_SECOND)
        
        if self.ai_enabled:
            try:
                return self._generate_script_with_ai(idea, niche_name, duration, target_words)
            except Exception as e:
                print(f"⚠️  AI script generation failed: {e}, using template")
                return self._generate_script_template(idea, target_words)
        else:
            return self._generate_script_template(idea, target_words)
    
    def _generate_script_with_ai(self, idea: str, niche_name: str, duration: int, 
                                   target_words: int) -> Dict[str, str]:
        """Generate script using Gemini AI"""
        
        prompt = f"""Buat script narasi untuk YouTube Shorts berdasarkan ide berikut:

Ide: {idea}
Niche: {niche_name}
Durasi target: {duration} detik
Jumlah kata: {target_words} kata (±10%)

ATURAN PENTING:
1. Hook kuat di 3 detik pertama untuk menahan viewers
2. Konten padat, informatif, dan engaging
3. Gunakan bahasa Indonesia yang santai tapi jelas
4. Strukturnya: Hook → Konten → CTA (Call to Action)
5. JANGAN gunakan kata "video ini" atau "di video ini"
6. Fokus langsung ke konten
7. Akhiri dengan ajakan follow/like yang natural
8. Setiap kalimat maksimal 15 kata (mudah dibaca)
9. Total {Config.SCRIPT_MIN_LINES}-{Config.SCRIPT_MAX_LINES} baris

Format output:
<script>
[Tulis script di sini, setiap baris adalah satu kalimat]
</script>

Berikan HANYA script tanpa penjelasan atau metadata lain."""

        response = self.model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Extract script from tags
        if '<script>' in result_text:
            script = result_text.split('<script>')[1].split('</script>')[0].strip()
        else:
            script = result_text
        
        # Clean up script
        lines = [line.strip() for line in script.split('\n') if line.strip()]
        script = '\n'.join(lines)
        
        # Calculate metrics
        word_count = len(script.split())
        estimated_duration = word_count / Config.WORDS_PER_SECOND
        
        return {
            'script': script,
            'estimated_duration': round(estimated_duration, 1),
            'word_count': word_count,
            'line_count': len(lines)
        }
    
    def _generate_script_template(self, idea: str, target_words: int) -> Dict[str, str]:
        """Generate script using template (fallback)"""
        
        # Simple template-based script
        lines = [
            f"Halo! Tahukah kamu tentang {idea}?",
            "Ini dia fakta menariknya!",
            "Pertama, ini sangat penting untuk dipahami.",
            "Kedua, banyak orang belum mengetahui hal ini.",
            "Ketiga, penerapannya sangat mudah dalam kehidupan sehari-hari.",
            "Jadi kesimpulannya, ini sangat bermanfaat!",
            "Follow untuk tips menarik lainnya!",
            "Like jika kamu setuju!",
            "Share ke teman-temanmu ya!"
        ]
        
        # Adjust number of lines based on target words
        target_lines = max(Config.SCRIPT_MIN_LINES, min(Config.SCRIPT_MAX_LINES, target_words // 10))
        selected_lines = lines[:target_lines]
        
        script = '\n'.join(selected_lines)
        word_count = len(script.split())
        estimated_duration = word_count / Config.WORDS_PER_SECOND
        
        return {
            'script': script,
            'estimated_duration': round(estimated_duration, 1),
            'word_count': word_count,
            'line_count': len(selected_lines)
        }
    
    def check_duplicate_script(self, script: str, similarity_threshold: float = 0.7) -> bool:
        """
        Check if script is too similar to existing scripts
        
        Args:
            script: Script to check
            similarity_threshold: Similarity threshold (0-1)
            
        Returns:
            bool: True if duplicate found
        """
        # Get recent scripts from database
        recent_videos = self.db.get_all_videos(limit=50)
        
        # Simple word-based similarity check
        script_words = set(script.lower().split())
        
        for video in recent_videos:
            existing_script = video.get('script', '')
            if not existing_script:
                continue
            
            existing_words = set(existing_script.lower().split())
            
            # Calculate Jaccard similarity
            if len(script_words) == 0 or len(existing_words) == 0:
                continue
            
            intersection = script_words.intersection(existing_words)
            union = script_words.union(existing_words)
            similarity = len(intersection) / len(union)
            
            if similarity >= similarity_threshold:
                return True
        
        return False
    
    def generate_video_metadata(self, idea: str, script: str, keywords: List[str]) -> Dict[str, any]:
        """
        Generate SEO-optimized metadata for YouTube video
        
        Returns:
            dict: {title, description, tags, hashtags}
        """
        # Generate short, catchy title (max 100 chars)
        title = idea[:97] + "..." if len(idea) > 100 else idea
        
        # Generate description
        description_lines = [
            title,
            "",
            script[:150] + "..." if len(script) > 150 else script,
            "",
            "🔔 Follow untuk konten menarik lainnya!",
            "👍 Like jika bermanfaat!",
            "💬 Comment pendapat kamu!",
            "",
            "#Shorts #YouTubeShorts"
        ]
        
        # Add keyword hashtags
        hashtags = [f"#{kw.replace(' ', '')}" for kw in keywords[:5]]
        description_lines.append(' '.join(hashtags))
        
        description = '\n'.join(description_lines)
        
        # Generate tags (max 500 chars total)
        tags = keywords + [
            "shorts",
            "youtube shorts",
            "viral",
            "trending",
            "indonesia"
        ]
        tags = list(set(tags))[:15]  # Max 15 tags
        
        return {
            'title': title,
            'description': description[:5000],  # YouTube max
            'tags': tags,
            'hashtags': hashtags
        }


# Singleton instance
_content_generator = None

def get_content_generator() -> ContentGenerator:
    """Get ContentGenerator singleton"""
    global _content_generator
    if _content_generator is None:
        _content_generator = ContentGenerator()
    return _content_generator
