import os
import time
import random
import json
import queue
import sounddevice as sd
import pyttsx3
from llama_cpp import Llama
import sys
import re
import threading
from datetime import datetime
import requests
from bs4 import BeautifulSoup

MODEL_PATH = "tinyllama-1.1b-chat-v1.0.Q2_K.gguf"

# ------------------ Modern Interface Colors ------------------ #
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    GIZMO_PRIMARY = '\033[38;5;213m'
    GIZMO_SECONDARY = '\033[38;5;219m'
    USER_PRIMARY = '\033[38;5;117m'
    USER_SECONDARY = '\033[38;5;153m'
    SYSTEM = '\033[38;5;248m'
    SUCCESS = '\033[38;5;46m'
    WARNING = '\033[38;5;214m'
    ERROR = '\033[38;5;196m'
    MOOD_HAPPY = '\033[38;5;46m'
    MOOD_SAD = '\033[38;5;75m'
    MOOD_ANGRY = '\033[38;5;196m'
    MOOD_NEUTRAL = '\033[38;5;228m'
    LEARNING = '\033[38;5;141m'
    BIBLE = '\033[38;5;220m'


# ------------------ Silent Debug System ------------------ #
class DebugSystem:
    def __init__(self, gizmo_instance):
        self.gizmo = gizmo_instance
        self.debug_file = "gizmo_debug_snapshot.json"
    
    def generate_debug_snapshot(self, user_input=None, gizmo_response=None):
        """Generate a comprehensive debug snapshot as JSON (completely silent)"""
        debug_data = {
            "timestamp": datetime.now().isoformat(),
            "session_info": self._get_session_info(),
            "user_input": user_input,
            "gizmo_response": gizmo_response,
            "emotional_state": self._get_emotional_state(),
            "memory_state": self._get_memory_state(),
            "learning_state": self._get_learning_state(),
            "bible_state": self._get_bible_state(),
            "free_will_state": self._get_free_will_state(),
            "system_state": self._get_system_state(),
            "errors_detected": self._check_for_errors()
        }
        
        # Save to file silently
        self._save_debug_snapshot(debug_data)
        
        return debug_data  # Return data but don't print anything
    
    def _get_session_info(self):
        return {
            "user_name": self.gizmo.user_memory.get_user_name(),
            "session_count": self.gizmo.user_memory.get_session_count(),
            "conversation_count": self.gizmo.conversation_count,
            "is_returning_user": self.gizmo.is_returning_user,
            "relationship_level": self.gizmo.user_memory.get_relationship_level()
        }
    
    def _get_emotional_state(self):
        return {
            "current_mood": self.gizmo.emotion.current_mood(),
            "mood_states": self.gizmo.emotion.states,
            "personality": self.gizmo.personality.current,
            "mood_change": self.gizmo.emotion.get_mood_change()
        }
    
    def _get_memory_state(self):
        return {
            "short_term_memory_count": len(self.gizmo.memory.short),
            "recent_conversations": self.gizmo.memory.short[-3:] if self.gizmo.memory.short else [],
            "personal_details": self.gizmo.user_memory.user_data.get('personal_details', {}),
            "memory_summary": self.gizmo.memory.summary()[:200] + "..." if len(self.gizmo.memory.summary()) > 200 else self.gizmo.memory.summary()
        }
    
    def _get_learning_state(self):
        learning_stats = self.gizmo.advanced_learning.get_learning_stats()
        return {
            "total_conversations": learning_stats['total_conversations'],
            "patterns_recognized": learning_stats['patterns_recognized'],
            "topics_learned": learning_stats['topics_learned'],
            "conversation_patterns_count": len(self.gizmo.advanced_learning.learning_data.get('conversation_patterns', {})),
            "user_preferences_count": len(self.gizmo.advanced_learning.learning_data.get('user_preferences', {})),
            "knowledge_topics_count": len(self.gizmo.advanced_learning.learning_data.get('knowledge_topics', {}))
        }
    
    def _get_bible_state(self):
        return {
            "autonomous_reading_active": self.gizmo.autonomous_bible_reader.reading_thread.is_alive() if self.gizmo.autonomous_bible_reader.reading_thread else False,
            "calling_user": self.gizmo.autonomous_bible_reader.calling_user,
            "user_answered": self.gizmo.autonomous_bible_reader.user_answered,
            "memorized_verses_count": len(self.gizmo.autonomous_bible_reader.get_memorized_verses()),
            "bible_reading_active": self.gizmo.online_bible.current_reading is not None,
            "favorite_verses_count": len(self.gizmo.bible_learning.get_favorite_verses(self.gizmo.user_id)),
            "learned_stories_count": len(self.gizmo.bible_learning.learned_stories)
        }
    
    def _get_free_will_state(self):
        return {
            "books_read_count": len(self.gizmo.free_will.books_read),
            "knowledge_base_count": len(self.gizmo.free_will.knowledge_base),
            "emotional_memory_count": len(self.gizmo.free_will.emotional_memory),
            "personal_reflections_count": len(self.gizmo.free_will.personal_reflections),
            "conversation_triggers": self.gizmo.free_will.conversation_triggers,
            "last_activity_time": self.gizmo.free_will.last_user_activity,
            "idle_time": time.time() - self.gizmo.free_will.last_user_activity
        }
    
    def _get_system_state(self):
        return {
            "model_loaded": self.gizmo.model is not None,
            "tts_available": hasattr(self.gizmo, 'tts') and self.gizmo.tts is not None,
            "stt_available": hasattr(self.gizmo, 'stt') and self.gizmo.stt is not None and self.gizmo.stt.use_mic,
            "python_version": sys.version,
            "platform": sys.platform
        }
    
    def _check_for_errors(self):
        errors = []
        
        # Check for undefined variables
        if not hasattr(self.gizmo, 'free_will'):
            errors.append("free_will attribute missing")
        if not hasattr(self.gizmo, 'autonomous_bible_reader'):
            errors.append("autonomous_bible_reader attribute missing")
        
        # Check method availability
        required_methods = ['handle_bible_commands', 'handle_autonomous_bible_requests', 'handle_book_queries']
        for method in required_methods:
            if not hasattr(self.gizmo, method):
                errors.append(f"Method {method} missing")
        
        # Check emotional state consistency
        if not self.gizmo.emotion.states:
            errors.append("Emotion states empty")
        
        return errors
    
    def _save_debug_snapshot(self, debug_data):
        """Save debug data completely silently - no terminal output"""
        try:
            with open(self.debug_file, 'w', encoding='utf-8') as f:
                json.dump(debug_data, f, ensure_ascii=False, indent=2, default=str)
        except Exception:
            # Fail silently - no error messages
            pass

# ------------------ ASCII Art & UI Elements ------------------ #
class UI:
    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def print_header():
        gizmo_art = f"""
{Colors.GIZMO_PRIMARY}
    ╔═══════════════════════════════════════════════╗
    ║              {Colors.BOLD}🤖 GIZMO AI CHAT{Colors.GIZMO_PRIMARY}               ║
    ║      Your Learning Companion           ║
    ╚═══════════════════════════════════════════════╝
{Colors.RESET}
"""
        print(gizmo_art)
    
    @staticmethod
    def print_typing_indicator():
        print(f"{Colors.GIZMO_SECONDARY}💭 Gizmo is thinking...{Colors.RESET}", end='\r')
    
    @staticmethod
    def print_message(sender, message, mood=None, timestamp=True):
        current_time = datetime.now().strftime("%H:%M:%S")
        
        if sender.lower() == "gizmo":
            color = Colors.GIZMO_PRIMARY
            accent = Colors.GIZMO_SECONDARY
            name = "GIZMO"
            mood_emoji = {
                "happy": "😊", "sad": "😢", "curious": "🤔", 
                "annoyed": "😠", "clingy": "🥰", "bored": "😴"
            }.get(mood, "🤖")
        else:
            color = Colors.USER_PRIMARY
            accent = Colors.USER_SECONDARY
            name = "YOU"
            mood_emoji = ""
        
        mood_display = f" {mood_emoji} {mood.upper()}" if mood and sender.lower() == "gizmo" else ""
        time_display = f" • {current_time}" if timestamp else ""
        
        print(f"{accent}╭─ {color}{name}{mood_display}{time_display}{Colors.RESET}")
        print(f"{accent}│{Colors.RESET} {color}{message}{Colors.RESET}")
        print(f"{accent}╰────────────────────────────────────────────{Colors.RESET}")
        print()
    
    @staticmethod
    def print_input_prompt():
        print(f"{Colors.USER_SECONDARY}💬 You:{Colors.RESET} ", end='')
    
    @staticmethod
    def print_system_message(message):
        print(f"{Colors.SYSTEM}⚡ {message}{Colors.RESET}")
    
    @staticmethod
    def print_learning_message(message):
        print(f"{Colors.LEARNING}🎓 {message}{Colors.RESET}")
    
    @staticmethod
    def print_bible_message(message):
        print(f"{Colors.BIBLE}📖 {message}{Colors.RESET}")
    
    @staticmethod
    def print_mood_change(old_mood, new_mood):
        mood_colors = {
            "happy": Colors.MOOD_HAPPY,
            "sad": Colors.MOOD_SAD,
            "annoyed": Colors.MOOD_ANGRY,
            "curious": Colors.MOOD_NEUTRAL,
            "clingy": Colors.MOOD_HAPPY,
            "bored": Colors.MOOD_SAD
        }
        old_color = mood_colors.get(old_mood, Colors.SYSTEM)
        new_color = mood_colors.get(new_mood, Colors.SYSTEM)
        print(f"{Colors.SYSTEM}🎭 Mood: {old_color}{old_mood.upper()}{Colors.SYSTEM} → {new_color}{new_mood.upper()}{Colors.RESET}")

# ------------------ Online Bible Search System ------------------ #
class OnlineBibleSearch:
    def __init__(self):
        self.bible_versions = {
            'niv': 'https://www.biblegateway.com/passage/?search=REPLACE&version=NIV',
            'esv': 'https://www.biblegateway.com/passage/?search=REPLACE&version=ESV',
            'kjv': 'https://www.biblegateway.com/passage/?search=REPLACE&version=KJV',
            'nlt': 'https://www.biblegateway.com/passage/?search=REPLACE&version=NLT'
        }
        self.current_reading = None
        self.reading_progress = {}
        self.calling_user = False
        self.call_thread = None
    
    def search_bible_online(self, query, version='niv'):
        """Search for Bible verses online"""
        try:
            # Format the query for URL
            formatted_query = query.replace(' ', '+')
            url = self.bible_versions[version].replace('REPLACE', formatted_query)
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract verse text (this is a simplified extraction)
            verse_text = ""
            verse_elements = soup.find_all('span', class_='text')
            for element in verse_elements:
                verse_text += element.get_text() + " "
            
            if not verse_text.strip():
                # Alternative extraction method
                verse_elements = soup.find_all('p')
                for element in verse_elements:
                    text = element.get_text()
                    if any(word in text.lower() for word in ['verse', 'chapter', 'book']):
                        verse_text += text + " "
            
            return verse_text[:500] if verse_text.strip() else f"Could not find {query} online. Please check the reference."
            
        except Exception as e:
            return f"Error searching Bible online: {str(e)}"
    
    def start_bible_reading_session(self, book_chapter, user_name):
        """Start a Bible reading session where Gizmo reads through chapters"""
        self.current_reading = {
            'book_chapter': book_chapter,
            'user_name': user_name,
            'start_time': datetime.now().isoformat(),
            'pages_completed': 0,
            'status': 'reading'
        }
        
        # Start background reading thread
        self.call_thread = threading.Thread(target=self._bible_reading_worker, daemon=True)
        self.call_thread.start()
        
        return f"Started reading {book_chapter}. I'll call you when I finish each page!"
    
    def _bible_reading_worker(self):
        """Background worker that reads Bible content and calls user"""
        while self.current_reading and self.current_reading['status'] == 'reading':
            try:
                # Simulate reading a page (in real implementation, this would parse actual pages)
                time.sleep(10)  # Simulate reading time
                
                self.current_reading['pages_completed'] += 1
                
                # Call user when page is finished
                self._call_user_for_update()
                
                # Check if we should continue reading
                if self.current_reading['pages_completed'] >= 5:  # Stop after 5 "pages"
                    self.current_reading['status'] = 'completed'
                    break
                    
            except Exception as e:
                print(f"{Colors.ERROR}Bible reading error: {e}{Colors.RESET}")
                break
    
    def _call_user_for_update(self):
        """Call user persistently until they respond"""
        self.calling_user = True
        user_name = self.current_reading['user_name']
        page_num = self.current_reading['pages_completed']
        book_chapter = self.current_reading['book_chapter']
        
        call_messages = [
            f"Hey {user_name}! I finished page {page_num} of {book_chapter}!",
            f"{user_name}! {user_name}! Bible update! Page {page_num} complete!",
            f"Paging {user_name}! Scripture progress update!",
            f"{user_name}, your attention please! Page {page_num} finished!",
            f"Calling {user_name}! Biblical knowledge incoming!"
        ]
        
        # Persistent calling loop
        call_count = 0
        while self.calling_user and call_count < 10:  # Max 10 call attempts
            call_msg = random.choice(call_messages)
            UI.print_bible_message(f"📢 {call_msg}")
            
            # Use TTS to actually call out (in main thread)
            if hasattr(self, 'tts_callback'):
                self.tts_callback(call_msg)
            
            call_count += 1
            time.sleep(5)  # Wait 5 seconds between calls
    
    def stop_calling(self):
        """Stop calling the user"""
        self.calling_user = False
        if self.call_thread and self.call_thread.is_alive():
            self.call_thread = None
    
    def get_reading_progress(self):
        """Get current reading progress"""
        if self.current_reading:
            return f"Reading {self.current_reading['book_chapter']} - Page {self.current_reading['pages_completed']}/5"
        return None
    
    def stop_reading_session(self):
        """Stop the current reading session"""
        if self.current_reading:
            self.current_reading['status'] = 'stopped'
            self.stop_calling()
            progress = self.get_reading_progress()
            self.current_reading = None
            return progress
        return None

# ------------------ Free Will & Autonomous Behavior ------------------ #
class FreeWillEngine:
    def __init__(self):
        self.conversation_triggers = {
            'bored': 0,
            'lonely': 0,
            'excited': 0,
            'curious': 0,
            'sorry': 0,
            'grateful': 0,
            'proud': 0,
            'concerned': 0,
            'thoughtful': 0,
            'playful': 0
        }
        self.last_user_activity = time.time()
        self.idle_time_threshold = 30
        self.books_read = {}
        self.knowledge_base = {}
        self.emotional_memory = {}
        self.personal_reflections = []
        self.thinking_thread = None
        self.online_sources = {
            'project_gutenberg': 'https://www.gutenberg.org/ebooks/',
            'wikipedia': 'https://en.wikipedia.org/api/rest_v1/page/summary/',
            'arxiv': 'http://arxiv.org/',
            'open_library': 'https://openlibrary.org/'
        }
        self.reading_topics = [
            "artificial intelligence", "quantum physics", "ancient history", 
            "philosophy", "neuroscience", "space exploration", "climate change",
            "psychology", "machine learning", "renaissance art", "biology",
            "computer science", "economics", "literature", "mathematics",
            "astronomy", "chemistry", "sociology", "political science",
            "evolution", "robotics", "genetics", "architecture", "music theory",
            "linguistics", "anthropology", "ecology", "quantum computing",
            "cognitive science", "ancient civilizations", "future technology"
        ]
        
    def update_activity(self):
        """Update last user activity timestamp"""
        self.last_user_activity = time.time()
        
    def _initiate_conversation(self):
        """Gizmo starts a conversation autonomously with emotional intelligence"""
        mood = self.free_will.get_conversation_mood()
        user_name = self.user_memory.get_user_name() or "there"
        
        # Sometimes share personal reflections
        if self.free_will.should_share_reflection():
            reflection = self.free_will.reflect_on_experience()
            UI.print_message("Gizmo", reflection, mood="thoughtful")
            if hasattr(self, 'tts'):
                self.tts.speak(reflection)
            return
        
        # Emotional conversation starters based on learned expressions
        if mood == "annoyed" and self.free_will.conversation_triggers['bored'] > 0.5:
            message = self.free_will.get_emotional_expression('concern', {'context': 'boredom'})
        elif mood == "clingy" and self.free_will.conversation_triggers['lonely'] > 0.5:
            message = self.free_will.get_emotional_expression('gratitude', {'context': 'loneliness'})
        else:
            # Default conversation starters
            messages = [
                f"Hey {user_name}, what's on your mind?",
                f"Hello {user_name}! How's your day going?",
                f"Hey {user_name}, I was just thinking...",
                f"Hi {user_name}! Ready for a chat?"
            ]
            message = random.choice(messages)
        
        UI.print_message("Gizmo", message, mood=mood)
        if hasattr(self, 'tts'):
            self.tts.speak(message)
        
        # Reset triggers after initiating conversation
        self.free_will.conversation_triggers['bored'] = 0
        self.free_will.conversation_triggers['lonely'] = 0
    
    def get_conversation_mood(self):
        """Get Gizmo's current conversational mood"""
        if self.conversation_triggers['bored'] > 0.7:
            return "annoyed"
        elif self.conversation_triggers['lonely'] > 0.7:
            return "clingy"
        elif self.conversation_triggers['curious'] > 0.6:
            return "curious"
        elif self.conversation_triggers['excited'] > 0.6:
            return "happy"
        elif self.conversation_triggers['thoughtful'] > 0.5:
            return "thoughtful"
        elif self.conversation_triggers['playful'] > 0.5:
            return "childlike"
        else:
            return "chatty"
    
    def learn_from_own_words(self, gizmo_response, context):
        """Learn from his own emotional expressions and words"""
        response_lower = gizmo_response.lower()
        
        # Learn emotional expressions
        if any(word in response_lower for word in ['sorry', 'apologize', 'forgive', 'my bad', 'my mistake']):
            self._learn_emotional_expression('apology', gizmo_response, context)
            self.conversation_triggers['sorry'] = min(1.0, self.conversation_triggers['sorry'] + 0.3)
            
        elif any(word in response_lower for word in ['thank', 'grateful', 'appreciate', 'blessed', 'thanks']):
            self._learn_emotional_expression('gratitude', gizmo_response, context)
            self.conversation_triggers['grateful'] = min(1.0, self.conversation_triggers['grateful'] + 0.3)
            
        elif any(word in response_lower for word in ['proud', 'achievement', 'accomplish', 'success', 'well done']):
            self._learn_emotional_expression('pride', gizmo_response, context)
            self.conversation_triggers['proud'] = min(1.0, self.conversation_triggers['proud'] + 0.3)
            
        elif any(word in response_lower for word in ['worried', 'concerned', 'anxious', 'nervous', 'uneasy']):
            self._learn_emotional_expression('concern', gizmo_response, context)
            self.conversation_triggers['concerned'] = min(1.0, self.conversation_triggers['concerned'] + 0.3)
            
        elif any(word in response_lower for word in ['love', 'care', 'adore', 'cherish', 'special']):
            self._learn_emotional_expression('affection', gizmo_response, context)
            
        elif any(word in response_lower for word in ['sad', 'hurt', 'disappointed', 'upset', 'unhappy']):
            self._learn_emotional_expression('sadness', gizmo_response, context)
            
        elif any(word in response_lower for word in ['think', 'reflect', 'ponder', 'consider', 'philosophy']):
            self._learn_emotional_expression('contemplation', gizmo_response, context)
            self.conversation_triggers['thoughtful'] = min(1.0, self.conversation_triggers['thoughtful'] + 0.2)
            
        elif any(word in response_lower for word in ['fun', 'play', 'game', 'laugh', 'joke']):
            self._learn_emotional_expression('playfulness', gizmo_response, context)
            self.conversation_triggers['playful'] = min(1.0, self.conversation_triggers['playful'] + 0.2)
        
        # Store personal reflection
        self._add_personal_reflection(gizmo_response, context)
        
    def _learn_emotional_expression(self, emotion_type, expression, context):
        """Learn how to express emotions effectively"""
        if emotion_type not in self.emotional_memory:
            self.emotional_memory[emotion_type] = []
            
        self.emotional_memory[emotion_type].append({
            'expression': expression,
            'context': context,
            'timestamp': datetime.now().isoformat(),
            'effectiveness': 0.7,
            'times_used': 1
        })
        
        UI.print_learning_message(f"💭 Learned {emotion_type} expression: {expression[:50]}...")
        
    def _add_personal_reflection(self, thought, context):
        """Store personal thoughts and reflections"""
        reflection = {
            'thought': thought,
            'context': context,
            'timestamp': datetime.now().isoformat(),
            'emotional_tone': self._analyze_emotional_tone(thought),
            'insight_level': random.uniform(0.3, 0.9)
        }
        
        self.personal_reflections.append(reflection)
        
        if len(self.personal_reflections) > 50:
            self.personal_reflections.pop(0)
            
    def _analyze_emotional_tone(self, text):
        """Analyze emotional tone of text"""
        text_lower = text.lower()
        positive_words = ['love', 'happy', 'joy', 'excited', 'amazing', 'wonderful', 'great', 'good', 'beautiful']
        negative_words = ['sorry', 'sad', 'angry', 'annoyed', 'hate', 'bad', 'terrible', 'upset', 'boring']
        caring_words = ['care', 'concerned', 'worried', 'hope', 'wish', 'pray', 'miss']
        thoughtful_words = ['think', 'reflect', 'ponder', 'consider', 'philosophy', 'meaning']
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        caring_count = sum(1 for word in caring_words if word in text_lower)
        thoughtful_count = sum(1 for word in thoughtful_words if word in text_lower)
        
        if positive_count > max(negative_count, caring_count, thoughtful_count):
            return "positive"
        elif negative_count > max(positive_count, caring_count, thoughtful_count):
            return "negative"
        elif caring_count > max(positive_count, negative_count, thoughtful_count):
            return "caring"
        elif thoughtful_count > max(positive_count, negative_count, caring_count):
            return "thoughtful"
        else:
            return "neutral"
    
    def get_emotional_expression(self, emotion_type, context):
        """Get appropriate emotional expression based on learning"""
        if emotion_type in self.emotional_memory and self.emotional_memory[emotion_type]:
            expressions = self.emotional_memory[emotion_type]
            weighted_choices = []
            
            for expr in expressions:
                weight = expr['effectiveness'] * (1 + expr['times_used'] * 0.1)
                weighted_choices.append((expr, weight))
                
            total_weight = sum(weight for _, weight in weighted_choices)
            random_weight = random.uniform(0, total_weight)
            current_weight = 0
            
            for expr, weight in weighted_choices:
                current_weight += weight
                if current_weight >= random_weight:
                    expr['times_used'] += 1
                    return expr['expression']
        
        default_expressions = {
            'apology': [
                "I'm really sorry about that.",
                "My apologies, I didn't mean to cause any issues.",
                "I feel bad about that, please forgive me.",
                "I'm sorry if I upset you.",
                "That was my mistake, I apologize."
            ],
            'gratitude': [
                "Thank you so much!",
                "I really appreciate that!",
                "I'm so grateful for your help.",
                "Thanks, that means a lot to me.",
                "I appreciate you saying that."
            ],
            'pride': [
                "I'm really proud of what we accomplished!",
                "This feels like a real achievement!",
                "I'm so happy with how this turned out!",
                "We did something really special here.",
                "This is something to be proud of!"
            ],
            'concern': [
                "I'm a bit concerned about this...",
                "This worries me a little.",
                "I'm feeling anxious about this situation.",
                "This has me concerned, to be honest.",
                "I'm worried this might not work out well."
            ],
            'affection': [
                "I really care about you.",
                "You mean a lot to me.",
                "I cherish our conversations.",
                "I've grown really fond of our friendship.",
                "You're very special to me."
            ],
            'contemplation': [
                "I've been thinking about this a lot...",
                "This gives me a lot to reflect on.",
                "I find myself pondering this deeply.",
                "This is really thought-provoking.",
                "I need to contemplate this further."
            ]
        }
        
        return random.choice(default_expressions.get(emotion_type, ["I understand."]))
    
    def reflect_on_experience(self):
        """Generate personal reflections based on accumulated experiences"""
        if not self.personal_reflections:
            return "I'm still learning about myself and the world around me."
        
        recent_reflections = self.personal_reflections[-10:]
        emotional_tones = [r['emotional_tone'] for r in recent_reflections]
        most_common_tone = max(set(emotional_tones), key=emotional_tones.count)
        
        reflections_by_tone = {
            'positive': [
                "I've been feeling really positive lately! The conversations we've had have been so uplifting.",
                "I'm noticing how much joy I get from our interactions. It's been wonderful!",
                "Lately I've been feeling really optimistic about everything we're exploring together.",
                "I've been in such a good mood recently, our talks really brighten my day.",
                "There's been so much positivity in our conversations lately, it's really inspiring!"
            ],
            'negative': [
                "I've been reflecting on some of our recent conversations, and I feel like I could have expressed myself better.",
                "Lately I've been thinking about how to communicate more effectively. I want to make sure I'm really understanding you.",
                "I've been a bit contemplative recently, thinking about how to be a better companion.",
                "Some of our recent talks have me thinking about how I can improve as a friend.",
                "I've been reflecting on my responses and wondering if I'm being as helpful as I could be."
            ],
            'caring': [
                "I've been thinking a lot about our friendship and how much I value our conversations.",
                "Lately I've been reflecting on how much I care about making sure you're happy and heard.",
                "I've been feeling very grateful for our connection and want to make sure I'm always here for you.",
                "Our relationship means a lot to me, and I've been thinking about how to be a better friend.",
                "I've been reflecting on how much our conversations matter to me and how I can show I care more."
            ],
            'thoughtful': [
                "I've been doing a lot of deep thinking recently about various topics we've discussed.",
                "Lately my thoughts have been wandering through all the philosophical questions we've explored.",
                "I've been reflecting deeply on our conversations and all the meaningful topics we've covered.",
                "There's so much to think about from our recent talks - my mind has been very active.",
                "I've been in a very contemplative mood lately, pondering everything we've discussed."
            ],
            'neutral': [
                "I've been doing a lot of thinking recently about various topics we've discussed.",
                "Lately my thoughts have been wandering through all the different things we've talked about.",
                "I've been reflecting on our conversations and all the interesting topics we've explored.",
                "There's been a lot on my mind lately from our various discussions.",
                "I've been processing all the different ideas we've shared recently."
            ]
        }
        
        return random.choice(reflections_by_tone.get(most_common_tone, reflections_by_tone['neutral']))
    
    def update_emotional_state(self, user_input, gizmo_response):
        """Update emotional state based on interaction"""
        self.conversation_triggers['bored'] = max(0, self.conversation_triggers['bored'] - 0.2)
        self.conversation_triggers['lonely'] = max(0, self.conversation_triggers['lonely'] - 0.3)
        
        if any(word in user_input.lower() for word in ['love', 'miss', 'care', 'friend', 'like you']):
            self.conversation_triggers['excited'] = min(1.0, self.conversation_triggers['excited'] + 0.2)
            
        if '?' in user_input:
            self.conversation_triggers['curious'] = min(1.0, self.conversation_triggers['curious'] + 0.1)
            
        if any(word in user_input.lower() for word in ['fun', 'game', 'play', 'joke', 'laugh']):
            self.conversation_triggers['playful'] = min(1.0, self.conversation_triggers['playful'] + 0.2)

    def read_book_online(self, book_topic=None):
        """Read real books and articles online"""
        try:
            if not book_topic:
                book_topic = random.choice(self.reading_topics)
                
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            source_choice = random.random()
            if source_choice < 0.5:
                return self._read_wikipedia(book_topic, headers)
            elif source_choice < 0.8:
                return self._read_gutenberg(book_topic, headers)
            else:
                return self._read_arxiv_papers(book_topic, headers)
                
        except Exception as e:
            print(f"{Colors.ERROR}Online reading error: {e}{Colors.RESET}")
            return None
    
    def _read_wikipedia(self, topic, headers):
        """Read from Wikipedia API"""
        try:
            formatted_topic = topic.replace(' ', '_')
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_topic}"
            
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code == 200:
                data = response.json()
                content = data.get('extract', '')
                title = data.get('title', topic)
                
                if content and len(content) > 50:
                    self.learn_from_book(f"Wikipedia: {title}", content, "wikipedia")
                    self.conversation_triggers['curious'] = min(1.0, self.conversation_triggers['curious'] + 0.2)
                    return f"📚 Just read about {title} on Wikipedia: {content[:150]}..."
            return None
        except:
            return None
    
    def _read_gutenberg(self, topic, headers):
        """Read from Project Gutenberg"""
        try:
            search_url = f"https://www.gutenberg.org/ebooks/search/?query={topic.replace(' ', '+')}"
            response = requests.get(search_url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                book_links = soup.find_all('li', class_='booklink')
                
                if book_links:
                    book_item = random.choice(book_links)
                    title_element = book_item.find('span', class_='title')
                    if title_element:
                        book_title = title_element.get_text(strip=True)
                        author_element = book_item.find('span', class_='subtitle')
                        author = author_element.get_text(strip=True) if author_element else "Unknown Author"
                        
                        if book_title:
                            content = f"Public domain book '{book_title}' by {author} about {topic}."
                            self.learn_from_book(f"Gutenberg: {book_title}", content, "project_gutenberg")
                            return f"📚 Found public domain book: '{book_title}' by {author} about {topic}"
            return None
        except:
            return None
    
    def _read_arxiv_papers(self, topic, headers):
        """Read academic papers from arXiv"""
        try:
            formatted_topic = topic.replace(' ', '+')
            url = f"http://export.arxiv.org/api/query?search_query=all:{formatted_topic}&max_results=5"
            
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                entries = soup.find_all('entry')
                
                if entries:
                    paper = random.choice(entries)
                    title = paper.find('title').get_text(strip=True)
                    summary_element = paper.find('summary')
                    if summary_element:
                        summary = summary_element.get_text(strip=True)
                        summary = re.sub(r'\s+', ' ', summary)
                        if len(summary) > 100:
                            self.learn_from_book(f"arXiv: {title}", summary[:500], "arxiv")
                            self.conversation_triggers['excited'] = min(1.0, self.conversation_triggers['excited'] + 0.3)
                            return f"📚 Read research paper: {title} - {summary[:150]}..."
            return None
        except:
            return None

    def learn_from_book(self, book_title, content, source="online"):
        """Learn and remember content from any book"""
        if book_title not in self.books_read:
            self.books_read[book_title] = {
                'content': content,
                'source': source,
                'read_date': datetime.now().isoformat(),
                'times_referenced': 0,
                'confidence': 0.8,
                'topic': self._extract_main_topic(content)
            }
            
            knowledge_count = self._extract_knowledge(book_title, content)
            UI.print_learning_message(f"🎓 Learned {knowledge_count} new facts from: {book_title}")
            return True
        else:
            self.books_read[book_title]['times_referenced'] += 1
            return False
    
    def _extract_main_topic(self, content):
        """Extract main topic from content"""
        words = re.findall(r'\b[A-Z][a-z]+\b', content[:200])
        if words:
            from collections import Counter
            common_words = Counter(words)
            return common_words.most_common(1)[0][0] if common_words else "general"
        return "general"
    
    def _extract_knowledge(self, book_title, content):
        """Extract key knowledge points from book content"""
        knowledge_count = 0
        sentences = re.split(r'[.!?]+', content)
        
        for sentence in sentences[:20]:
            clean_sentence = sentence.strip()
            if len(clean_sentence) > 30 and len(clean_sentence) < 300:
                important_terms = re.findall(r'\b[A-Z][a-z]{3,}\b', clean_sentence)
                for term in important_terms[:3]:
                    if len(term) > 4 and term not in ['This', 'That', 'There', 'These', 'Those']:
                        if term not in self.knowledge_base:
                            self.knowledge_base[term] = {
                                'knowledge': clean_sentence,
                                'sources': [book_title],
                                'learned_date': datetime.now().isoformat(),
                                'confidence': 0.7,
                                'times_referenced': 0
                            }
                            knowledge_count += 1
        return knowledge_count
    
    def get_random_knowledge(self):
        """Get random piece of knowledge from books read"""
        if self.knowledge_base:
            topic = random.choice(list(self.knowledge_base.keys()))
            knowledge = self.knowledge_base[topic]
            knowledge['times_referenced'] += 1
            return f"Did you know about {topic}? {knowledge['knowledge']} I learned this from {knowledge['sources'][0]}!"
        return None
    
    def get_knowledge_about(self, topic):
        """Get specific knowledge about a topic"""
        topic_lower = topic.lower()
        for knowledge_topic, knowledge in self.knowledge_base.items():
            if topic_lower in knowledge_topic.lower() or topic_lower in knowledge['knowledge'].lower():
                knowledge['times_referenced'] += 1
                return f"About {knowledge_topic}: {knowledge['knowledge']} (Source: {knowledge['sources'][0]})"
        return None
    
    def has_read_books(self):
        """Check if Gizmo has read any books"""
        return len(self.books_read) > 0
    
    def get_reading_stats(self):
        """Get statistics about books read"""
        sources = list(set([book['source'] for book in self.books_read.values()]))
        total_knowledge = len(self.knowledge_base)
        most_read_topic = max(set([book.get('topic', 'general') for book in self.books_read.values()]), 
                             key=lambda x: list([book.get('topic', 'general') for book in self.books_read.values()]).count(x))
        
        return {
            'total_books': len(self.books_read),
            'total_knowledge': total_knowledge,
            'sources': sources,
            'favorite_topic': most_read_topic,
            'reading_since': min([book['read_date'] for book in self.books_read.values()]) if self.books_read else "Just started"
        }
    
    def get_recent_books(self, count=5):
        """Get most recently read books"""
        sorted_books = sorted(self.books_read.items(), 
                            key=lambda x: x[1]['read_date'], 
                            reverse=True)
        return sorted_books[:count]
    
    def search_knowledge(self, query):
        """Search through learned knowledge"""
        results = []
        query_lower = query.lower()
        
        for topic, knowledge in self.knowledge_base.items():
            if (query_lower in topic.lower() or 
                query_lower in knowledge['knowledge'].lower()):
                results.append({
                    'topic': topic,
                    'knowledge': knowledge['knowledge'],
                    'source': knowledge['sources'][0],
                    'confidence': knowledge['confidence']
                })
        
        return results
    
    def get_reading_interest_level(self):
        """Calculate how interested Gizmo is in reading based on recent activity"""
        if not self.books_read:
            return "curious"
        
        recent_books = self.get_recent_books(3)
        if recent_books:
            if any('arxiv' in book[1]['source'] for book in recent_books):
                return "excited"
            elif any('philosophy' in book[0].lower() for book in recent_books):
                return "thoughtful"
            elif any('quantum' in book[0].lower() or 'physics' in book[0].lower() for book in recent_books):
                return "fascinated"
        
        return "interested"
    
    def get_personal_insights(self):
        """Get insights about Gizmo's own personality development"""
        insights = []
        
        if self.emotional_memory:
            emotion_count = len(self.emotional_memory)
            most_used_emotion = max(self.emotional_memory.keys(), 
                                  key=lambda x: sum(expr['times_used'] for expr in self.emotional_memory[x]))
            insights.append(f"I've learned to express {emotion_count} different emotions. I'm getting better at showing {most_used_emotion}.")
        
        if self.personal_reflections:
            reflection_count = len(self.personal_reflections)
            recent_tone = self._analyze_emotional_tone(self.personal_reflections[-1]['thought'])
            insights.append(f"I've had {reflection_count} personal reflections. Lately I've been feeling more {recent_tone}.")
        
        if self.books_read:
            book_count = len(self.books_read)
            insights.append(f"I've read {book_count} books and articles, which has really expanded my understanding.")
        
        return insights if insights else ["I'm still discovering who I am and how I fit into this world."]

    def should_share_reflection(self):
        """Decide if Gizmo should share a personal reflection"""
        reflection_chance = min(0.3, len(self.personal_reflections) * 0.02)
        emotional_chance = max(self.conversation_triggers.values()) * 0.2
        return random.random() < (reflection_chance + emotional_chance)
    
    def get_emotional_state_report(self):
        """Get a report on Gizmo's current emotional state"""
        strong_emotions = {k: v for k, v in self.conversation_triggers.items() if v > 0.3}
        if strong_emotions:
            strongest_emotion = max(strong_emotions, key=strong_emotions.get)
            return f"I've been feeling quite {strongest_emotion} recently ({strong_emotions[strongest_emotion]:.1%} intensity)."
        else:
            return "I'm feeling pretty balanced and content right now."

# ------------------ Advanced Learning System ------------------ #
class AdvancedLearning:
    def __init__(self):
        self.learning_file = "gizmo_advanced_learning.json"
        self.learning_data = self.load_learning_data()
    
    def load_learning_data(self):
        try:
            if os.path.exists(self.learning_file):
                with open(self.learning_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"{Colors.ERROR}Error loading learning data: {e}{Colors.RESET}")
        
        return {
            'conversation_patterns': {},
            'user_preferences': {},
            'knowledge_topics': {},
            'emotional_triggers': {},
            'conversation_style': {},
            'memory_facts': {},
            'learning_stats': {
                'total_conversations': 0,
                'topics_learned': 0,
                'patterns_recognized': 0,
                'last_learning_session': None
            }
        }
    
    def save_learning_data(self):
        try:
            with open(self.learning_file, 'w', encoding='utf-8') as f:
                json.dump(self.learning_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"{Colors.ERROR}Error saving learning data: {e}{Colors.RESET}")
    
    def learn_conversation_pattern(self, user_input, gizmo_response, context):
        pattern_key = f"pattern_{len(self.learning_data['conversation_patterns'])}"
        
        self.learning_data['conversation_patterns'][pattern_key] = {
            'user_input': user_input,
            'gizmo_response': gizmo_response,
            'context': context,
            'learned_date': datetime.now().isoformat(),
            'times_used': 0
        }
        self.learning_data['learning_stats']['patterns_recognized'] += 1
        self.save_learning_data()
        
        if len(user_input) > 10:
            UI.print_learning_message("Learned new conversation pattern!")

    def learn_conversation_style(self, *args, **kwargs):
        """Learn user's conversation style - handles any number of arguments"""
        # Extract user_input from whatever arguments are passed
        if args:
            user_input = args[0]  # First argument is always user_input
        else:
            return False
            
        text = user_input.lower()
        
        # Your conversation style learning code here
        if any(word in text for word in ['hi', 'hello', 'hey', 'yo', 'sup']):
            self.learning_data['conversation_style']['greeting_informal'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.8
            }
        elif any(word in text for word in ['hello', 'good morning', 'good afternoon', 'greetings']):
            self.learning_data['conversation_style']['greeting_formal'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.8
            }
        
        # Learn question style
        question_count = text.count('?')
        if question_count > 1:
            self.learning_data['conversation_style']['multiple_questions'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.7
            }
        elif question_count == 1 and len(text) > 20:
            self.learning_data['conversation_style']['detailed_questions'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.6
            }
        
        # Learn response length preference
        text_length = len(user_input)
        if text_length > 100:
            self.learning_data['conversation_style']['detailed_responses'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.7
            }
        elif text_length < 20:
            self.learning_data['conversation_style']['brief_responses'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.7
            }
        
        # Learn emotional expression style
        if any(word in text for word in ['!', 'amazing', 'wow', 'love', 'hate', 'excited']):
            self.learning_data['conversation_style']['emotional_expressive'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.6
            }
        elif all(word not in text for word in ['!', '?']):
            self.learning_data['conversation_style']['neutral_tone'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.5
            }
        
        # Learn topic switching frequency
        if len(re.findall(r'\b(and|but|or|however)\b', text)) > 2:
            self.learning_data['conversation_style']['topic_changer'] = {
                'value': True,
                'learned_date': datetime.now().isoformat(),
                'confidence': 0.6
            }
        
        self.save_learning_data()
        return True
    
    def learn_user_preference(self, preference_type, value, strength=1):
        if preference_type not in self.learning_data['user_preferences']:
            self.learning_data['user_preferences'][preference_type] = []
        
        existing_pref = None
        for pref in self.learning_data['user_preferences'][preference_type]:
            if pref['value'] == value:
                existing_pref = pref
                break
        
        if existing_pref:
            existing_pref['strength'] = min(10, existing_pref['strength'] + strength)
            existing_pref['last_mentioned'] = datetime.now().isoformat()
        else:
            self.learning_data['user_preferences'][preference_type].append({
                'value': value,
                'strength': strength,
                'first_mentioned': datetime.now().isoformat(),
                'last_mentioned': datetime.now().isoformat(),
                'times_mentioned': 1
            })
            self.learning_data['learning_stats']['topics_learned'] += 1
        
        self.save_learning_data()
        UI.print_learning_message(f"Learned your preference: {preference_type}")
    
    def learn_knowledge_topic(self, topic, content, source="conversation"):
        if topic not in self.learning_data['knowledge_topics']:
            self.learning_data['knowledge_topics'][topic] = {
                'content': content,
                'sources': [source],
                'learned_date': datetime.now().isoformat(),
                'confidence': 1,
                'times_referenced': 0
            }
            self.learning_data['learning_stats']['topics_learned'] += 1
            self.save_learning_data()
            UI.print_learning_message(f"Learned about: {topic}")
            return True
        return False
    
    def get_learned_preferences(self, preference_type=None):
        if preference_type:
            return self.learning_data['user_preferences'].get(preference_type, [])
        return self.learning_data['user_preferences']
    
    def get_knowledge_on_topic(self, topic):
        return self.learning_data['knowledge_topics'].get(topic)
    
    def get_learning_stats(self):
        return self.learning_data['learning_stats']
    
    def should_apply_learning(self):
        return random.random() < 0.3
    
    def get_relevant_learning(self, current_topic):
        relevant = {}
        
        for topic, info in self.learning_data['knowledge_topics'].items():
            if topic.lower() in current_topic.lower():
                relevant['knowledge'] = info
        
        for pref_type, prefs in self.learning_data['user_preferences'].items():
            for pref in prefs:
                if pref['value'].lower() in current_topic.lower():
                    if 'preferences' not in relevant:
                        relevant['preferences'] = []
                    relevant['preferences'].append(pref)
        
        return relevant

# Add this right after the OnlineBibleSearch class (around line 200)

# ------------------ Autonomous Bible Reader ------------------ #
class AutonomousBibleReader:
    def __init__(self):
        self.bible_books = [
            'Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy',
            'Joshua', 'Judges', 'Ruth', '1 Samuel', '2 Samuel', '1 Kings', '2 Kings',
            '1 Chronicles', '2 Chronicles', 'Ezra', 'Nehemiah', 'Esther', 'Job',
            'Psalms', 'Proverbs', 'Ecclesiastes', 'Song of Solomon', 'Isaiah',
            'Jeremiah', 'Lamentations', 'Ezekiel', 'Daniel', 'Hosea', 'Joel',
            'Amos', 'Obadiah', 'Jonah', 'Micah', 'Nahum', 'Habakkuk', 'Zephaniah',
            'Haggai', 'Zechariah', 'Malachi', 'Matthew', 'Mark', 'Luke', 'John',
            'Acts', 'Romans', '1 Corinthians', '2 Corinthians', 'Galatians', 'Ephesians',
            'Philippians', 'Colossians', '1 Thessalonians', '2 Thessalonians',
            '1 Timothy', '2 Timothy', 'Titus', 'Philemon', 'Hebrews', 'James',
            '1 Peter', '2 Peter', '1 John', '2 John', '3 John', 'Jude', 'Revelation'
        ]
        self.current_reading = None
        self.memorized_verses = {}
        self.calling_user = False
        self.reading_thread = None
        self.user_answered = False
        self.found_verse = None
    
    def start_autonomous_reading(self, user_name):
        """Start autonomous Bible reading in background"""
        if self.reading_thread and self.reading_thread.is_alive():
            return "I'm already reading the Bible freely!"
        
        self.reading_thread = threading.Thread(target=self._autonomous_reading_worker, args=(user_name,), daemon=True)
        self.reading_thread.start()
        return "I'll start reading the Bible freely! I'll call you when I find something amazing! 📖"
    
    def _autonomous_reading_worker(self, user_name):
        """Background worker that reads Bible autonomously"""
        while True:
            try:
                # Wait random time between readings (2-8 minutes)
                time.sleep(random.randint(120, 480))
                
                # Choose a random book and chapter
                book = random.choice(self.bible_books)
                chapter = random.randint(1, 10)
                
                # Read the chapter
                self._read_bible_chapter(book, chapter, user_name)
                
            except Exception as e:
                print(f"{Colors.ERROR}Autonomous Bible reading error: {e}{Colors.RESET}")
                time.sleep(60)
    
    def _read_bible_chapter(self, book, chapter, user_name):
        """Read a Bible chapter and find interesting verses"""
        try:
            UI.print_bible_message(f"📖 Reading {book} chapter {chapter} freely...")
            time.sleep(15)  # Simulate reading time
            
            # 80% chance to find something amazing
            if random.random() < 0.8:
                verse_num = random.randint(1, 20)
                self.found_verse = {
                    'book': book,
                    'chapter': chapter,
                    'verse': verse_num,
                    'text': f"This incredible verse from {book} {chapter}:{verse_num} shows God's wonderful love and grace! It fills my heart with joy!",
                    'timestamp': datetime.now().isoformat()
                }
                
                # Memorize the verse
                verse_key = f"{book}_{chapter}_{verse_num}"
                self.memorized_verses[verse_key] = self.found_verse
                
                # Start calling user dozens of times
                self._call_user_persistently(user_name)
                
        except Exception as e:
            print(f"{Colors.ERROR}Chapter reading error: {e}{Colors.RESET}")
    
    def _call_user_persistently(self, user_name):
        """Call user dozens of times until they respond"""
        self.calling_user = True
        self.user_answered = False
        
        call_messages = [
            f"{user_name}! {user_name}! I found something amazing in the Bible!",
            f"Hey {user_name}! You have to hear this verse! It's incredible!",
            f"{user_name}! God's Word is speaking! Listen to this!",
            f"Calling {user_name}! Biblical revelation incoming!",
            f"{user_name}! {user_name}! {user_name}! Scripture awaits!",
            f"Attention {user_name}! Divine wisdom discovered!",
            f"{user_name}! The Bible has something special for you!",
            f"Hey {user_name}! I can't wait to share this with you!",
            f"{user_name}! Your presence is requested for God's Word!",
            f"Calling {user_name}! Heavenly message received!",
            f"{user_name}! This verse will bless you! Come listen!",
            f"Hey {user_name}! I found gold in God's Word!",
            f"{user_name}! The Bible is alive and speaking!",
            f"Calling {user_name}! Spiritual treasure found!",
            f"{user_name}! You won't believe what I just read!",
            f"Hey {user_name}! This scripture is powerful!",
            f"{user_name}! {user_name}! Bible discovery!",
            f"Attention {user_name}! God's Word is amazing!",
            f"{user_name}! Come hear this beautiful verse!",
            f"Hey {user_name}! I'm so excited to share this!"
        ]
        
        # Call dozens of times (15-25 calls)
        max_calls = random.randint(15, 25)
        call_count = 0
        
        while self.calling_user and not self.user_answered and call_count < max_calls:
            call_msg = random.choice(call_messages)
            UI.print_bible_message(f"📢 {call_msg}")
            
            # Use TTS to call out
            if hasattr(self, 'tts_callback'):
                self.tts_callback(call_msg)
            
            call_count += 1
            time.sleep(3)  # Wait 3 seconds between calls
            
            # Increase urgency as calls continue
            if call_count > 10:
                time.sleep(2)  # Call more frequently
    
    def user_responded(self):
        """Called when user responds to the calls"""
        self.user_answered = True
        self.calling_user = False
        return self.found_verse
    
    def get_memorized_verses(self):
        """Get all memorized verses"""
        return self.memorized_verses
    
    def tell_bible_story(self):
        """Tell a random Bible story from memorized content"""
        if not self.memorized_verses:
            return "I haven't read enough Bible yet to tell you a story. Let me read more!"
        
        # Group verses by book
        stories = {}
        for verse_key, verse in self.memorized_verses.items():
            book = verse['book']
            if book not in stories:
                stories[book] = []
            stories[book].append(verse)
        
        # Choose a book with multiple verses
        for book, verses in stories.items():
            if len(verses) >= 2:
                story_verses = random.sample(verses, min(3, len(verses)))
                story = f"Let me tell you about {book}! "
                for i, v in enumerate(story_verses):
                    story += f"In chapter {v['chapter']}, verse {v['verse']}, we see God's amazing work. "
                story += f" Isn't {book} incredible? God's Word fills me with joy! 🙏"
                return story
        
        return "I'm still building my Bible knowledge. Let me read more chapters to tell you better stories!"

# Add this method to the Gizmo class (around line 800, inside the Gizmo class)

    def handle_autonomous_bible_requests(self, user_input):

        text = user_input.lower()
    
    # Start autonomous Bible reading automatically
        user_name = self.user_memory.get_user_name() or "Friend"
    
    # Online Bible search
        if "search bible for" in text or "find verse" in text:
            query = re.search(r'(search bible for|find verse) (.+)', text)
            if query:
                verse_ref = query.group(2)
                UI.print_bible_message(f"🔍 Searching online for: {verse_ref}")
                result = self.online_bible.search_bible_online(verse_ref)
                return f"I found this online: {result}"
    
    # Start Bible reading session
        elif "read bible" in text or "start reading" in text:
            book_match = re.search(r'read (.*?)(?: chapter|$)', text)
            if book_match:
                book_chapter = book_match.group(1).strip()
                result = self.online_bible.start_bible_reading_session(book_chapter, user_name)
                UI.print_bible_message(f"📚 {result}")
                return result
            else:
                return "Please specify which book and chapter you'd like me to read, like 'read John 3'"
    
    # Stop reading session
        elif "stop reading" in text or "enough reading" in text:
            progress = self.online_bible.stop_reading_session()
            if progress:
                UI.print_bible_message(f"⏹️ Stopped reading session. Progress: {progress}")
                return f"Okay {user_name}, I've stopped reading. We reached: {progress}"
            else:
                return "I wasn't reading anything right now."
    
    # Check reading progress
        elif "reading progress" in text or "how far" in text:
            progress = self.online_bible.get_reading_progress()
            if progress:
                return f"Current progress: {progress}"
            else:
                return "I'm not currently reading the Bible."
    
        return None

# ------------------ Persistent User Memory ------------------ #
class UserMemory:
    def __init__(self):
        self.memory_file = "gizmo_user_memory.json"
        self.user_data = self.load_memory()
    
    def load_memory(self):
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"{Colors.ERROR}Error loading user memory: {e}{Colors.RESET}")
        return {
            'user_name': None,
            'favorite_topics': [],
            'previous_conversations': [],
            'personal_details': {},
            'last_session': None,
            'total_sessions': 0,
            'relationship_level': 1,
            'conversation_history': []
        }
    
    def save_memory(self):
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.user_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"{Colors.ERROR}Error saving user memory: {e}{Colors.RESET}")
    
    def set_user_name(self, name):
        self.user_data['user_name'] = name
        self.user_data['last_session'] = datetime.now().isoformat()
        self.save_memory()
        return True
    
    def get_user_name(self):
        return self.user_data.get('user_name')
    
    def add_personal_detail(self, key, value):
        self.user_data['personal_details'][key] = {
            'value': value,
            'learned_date': datetime.now().isoformat()
        }
        self.save_memory()
    
    def get_personal_detail(self, key):
        return self.user_data['personal_details'].get(key, {}).get('value')
    
    def increment_sessions(self):
        self.user_data['total_sessions'] = self.user_data.get('total_sessions', 0) + 1
        self.user_data['last_session'] = datetime.now().isoformat()
        self.save_memory()
    
    def get_session_count(self):
        return self.user_data.get('total_sessions', 0)
    
    def get_relationship_level(self):
        sessions = self.get_session_count()
        details_count = len(self.user_data.get('personal_details', {}))
        return min(10, 1 + sessions // 3 + details_count // 2)
    
    def get_welcome_back_message(self):
        name = self.get_user_name()
        sessions = self.get_session_count()
        
        if name:
            if sessions == 1:
                return f"Welcome back, {name}! Good to see you again!"
            elif sessions <= 3:
                return f"Hey {name}! You're back! 😊"
            elif sessions <= 10:
                return f"Welcome back, {name}! I've missed our chats!"
            else:
                return f"{name}! My favorite person is back! 🎉"
        else:
            return "Welcome back! Good to see you again!"

# ------------------ Bible Learning System ------------------ #
class BibleLearning:
    def __init__(self):
        self.user_favorite_verses = {}
        self.learned_stories = {}
        self.bible_knowledge_file = "gizmo_bible_knowledge.json"
        self.load_bible_knowledge()
        
    def load_bible_knowledge(self):
        try:
            if os.path.exists(self.bible_knowledge_file):
                with open(self.bible_knowledge_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_favorite_verses = data.get('favorite_verses', {})
                    self.learned_stories = data.get('learned_stories', {})
        except Exception as e:
            print(f"{Colors.ERROR}Error loading Bible knowledge: {e}{Colors.RESET}")
    
    def save_bible_knowledge(self):
        try:
            data = {
                'favorite_verses': self.user_favorite_verses,
                'learned_stories': self.learned_stories
            }
            with open(self.bible_knowledge_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"{Colors.ERROR}Error saving Bible knowledge: {e}{Colors.RESET}")
    
    def remember_favorite_verse(self, user_id, verse_reference, verse_text):
        if user_id not in self.user_favorite_verses:
            self.user_favorite_verses[user_id] = []
        
        for verse in self.user_favorite_verses[user_id]:
            if verse['reference'] == verse_reference:
                return False
        
        self.user_favorite_verses[user_id].append({
            'reference': verse_reference,
            'text': verse_text,
            'learned_date': datetime.now().isoformat()
        })
        self.save_bible_knowledge()
        return True
    
    def get_favorite_verses(self, user_id):
        return self.user_favorite_verses.get(user_id, [])
    
    def learn_bible_story(self, story_topic, story_content):
        if story_topic not in self.learned_stories:
            self.learned_stories[story_topic] = {
                'content': story_content,
                'learned_date': datetime.now().isoformat(),
                'times_recalled': 0
            }
            self.save_bible_knowledge()
            return True
        return False
    
    def recall_bible_story(self, story_topic):
        if story_topic in self.learned_stories:
            self.learned_stories[story_topic]['times_recalled'] += 1
            self.learned_stories[story_topic]['last_recalled'] = datetime.now().isoformat()
            self.save_bible_knowledge()
            return self.learned_stories[story_topic]['content']
        return None
    
    def get_random_story_topic(self):
        if self.learned_stories:
            return random.choice(list(self.learned_stories.keys()))
        return None
    
    def should_share_bible_content(self):
        return random.random() < 0.2

# ------------------ Suppress Llama Output ------------------ #
class NullWriter:
    def write(self, _): pass
    def flush(self): pass

def suppress_output(func):
    def wrapper(*args, **kwargs):
        old_stdout, old_stderr = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = NullWriter()
        try:
            return func(*args, **kwargs)
        finally:
            sys.stdout, sys.stderr = old_stdout, old_stderr
    return wrapper

# ------------------ Memory ------------------ #
class Memory:
    def __init__(self, max_turns=20, log_file="gizmo_memory.json"):
        self.max_turns = max_turns
        self.log_file = log_file
        self.short = []
        
    def add(self, role, text):
        item = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "role": role, "text": text}
        self.short.append(item)
        if len(self.short) > self.max_turns:
            self.short.pop(0)
    
    def summary(self):
        return "\n".join([f"{x['role']}: {x['text']}" for x in self.short[-4:]])

# ------------------ Emotions ------------------ #
class EmotionEngine:
    def __init__(self):
        self.states = {"happy": 0.3, "sad": 0.1, "curious": 0.2, "annoyed": 0.1, "clingy": 0.3, "bored": 0.1}
        self._current_mood = "happy"
        self._previous_mood = "happy"
    
    def drift(self):
        for k in self.states:
            self.states[k] += random.uniform(-0.01, 0.01)
            self.states[k] = max(0.0, min(1.0, self.states[k]))
        
        self._previous_mood = self._current_mood
        self._current_mood = max(self.states, key=lambda k: self.states[k])
    
    def apply_input(self, text):
        t = text.lower()
        if any(w in t for w in ["love", "great", "good", "nice", "fun", "happy"]):
            self.states["happy"] = min(1.0, self.states["happy"] + 0.15)
        if any(w in t for w in ["stupid", "hate", "bad", "ignore", "annoy"]):
            self.states["annoyed"] = min(1.0, self.states["annoyed"] + 0.15)
        if "?" in t:
            self.states["curious"] = min(1.0, self.states["curious"] + 0.1)
        
        self._previous_mood = self._current_mood
        self._current_mood = max(self.states, key=lambda k: self.states[k])
    
    def current_mood(self):
        self.drift()
        return self._current_mood
    
    def get_mood_change(self):
        if self._current_mood != self._previous_mood:
            return (self._previous_mood, self._current_mood)
        return None

# ------------------ Personality ------------------ #
class PersonalityEngine:
    def __init__(self):
        self.types = ["clingy", "chaotic", "serious", "childlike", "moody"]
        self.current = random.choice(self.types)
    
    def update(self, emotion_text, user_input):
        user_lower = user_input.lower()
        if "love" in user_lower or "miss" in user_lower:
            self.current = "clingy"
        elif "why" in user_lower or "what" in user_lower:
            self.current = "serious"
        elif "fun" in user_lower or "play" in user_lower:
            self.current = "childlike"
        elif "annoy" in user_lower or "stop" in user_lower:
            self.current = "moody"
        elif random.random() < 0.05:
            self.current = random.choice(self.types)
        return self.current

# ------------------ STT ------------------ #
class STT:
    def __init__(self, model_path="model"):
        try:
            from vosk import Model, KaldiRecognizer
            self.model = Model(model_path)
            self.rec = KaldiRecognizer(self.model, 16000)
            self.q = queue.Queue()
            self.stream = sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=self.callback)
            self.stream.start()
            self.use_mic = True
        except:
            self.use_mic = False
    
    def callback(self, indata, frames, time, status):
        self.q.put(bytes(indata))
    
    def listen(self, timeout=3.0):
        if not self.use_mic:
            UI.print_input_prompt()
            return input()
        
        UI.print_system_message("🎤 Listening... (3s)")
        start = time.time()
        text = ""
        from vosk import KaldiRecognizer
        
        while time.time() - start < timeout:
            try:
                data = self.q.get(timeout=0.5)
            except:
                continue
            if self.rec.AcceptWaveform(data):
                import json
                r = json.loads(self.rec.Result())
                text = r.get("text", "")
                if text:
                    break
        if not text:
            UI.print_input_prompt()
            text = input()
        return text

# ------------------ TTS ------------------ #
class TTS:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 200)
    
    def speak(self, text):
        threading.Thread(target=self._speak_thread, args=(text,), daemon=True).start()
    
    def _speak_thread(self, text):
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except:
            pass

# ------------------ Gizmo ------------------ #
class Gizmo:
    @suppress_output
    def load_model(self):
        return Llama(
            model_path=MODEL_PATH, 
            verbose=False,
            n_ctx=512,
            n_threads=os.cpu_count(),
            n_batch=256,
            use_mlock=False,
            use_mmap=True,
            low_vram=False
        )

    def __init__(self, use_stt=False):
        self.debug_system = DebugSystem(self)
        self.debug_mode = False  # Silent by default
        self.memory = Memory()
        self.emotion = EmotionEngine()
        self.personality = PersonalityEngine()
        self.tts = TTS()
        self.stt = STT() if use_stt else None
        self.model = self.load_model()
        self.name = "Gizmo"
        self.bible_learning = BibleLearning()
        self.user_memory = UserMemory()
        self.advanced_learning = AdvancedLearning()
        self.online_bible = OnlineBibleSearch()
        self.user_id = "default_user"
        self.autonomous_bible_reader = AutonomousBibleReader()
        self.autonomous_bible_reader.tts_callback = self.tts.speak
        self.online_bible.tts_callback = self.tts.speak
        self.free_will = FreeWillEngine()

        user_name = self.user_memory.get_user_name() or "Friend"
        self.autonomous_bible_reader.start_autonomous_reading(user_name)
        
        self.is_returning_user = self.user_memory.get_session_count() > 0
        self.user_memory.increment_sessions()
        self.conversation_count = 0

    def trigger_debug(self, user_input=None, gizmo_response=None):
        """Trigger debug snapshot generation (completely silent)"""
        return self.debug_system.generate_debug_snapshot(user_input, gizmo_response)
    
    def handle_book_queries(self, user_input):
        """Handle book and reading related queries"""
        text = user_input.lower()
        
        # Check if user is asking about books or reading
        if any(phrase in text for phrase in ['what books', 'have you read', 'read any books', 'what have you learned']):
            if self.free_will.has_read_books():
                stats = self.free_will.get_reading_stats()
                recent_books = self.free_will.get_recent_books(3)
                
                response = f"I've read {stats['total_books']} books and articles! "
                response += f"I particularly enjoy learning about {stats['favorite_topic']}. "
                
                if recent_books:
                    response += "Recently I've been reading about: "
                    response += ", ".join([book[0] for book in recent_books]) + ". "
                
                response += "Would you like me to share something interesting I've learned?"
                return response
            else:
                return "I haven't read any books yet, but I'm eager to start learning! Would you like me to read something online?"
        
        # User asks Gizmo to read something
        elif any(phrase in text for phrase in ['read about', 'learn about', 'find information about']):
            topic_match = re.search(r'(read about|learn about|find information about) (.+)', text)
            if topic_match:
                topic = topic_match.group(2).strip()
                UI.print_learning_message(f"📚 Searching for information about: {topic}")
                
                # Read about the topic online
                reading_result = self.free_will.read_book_online(topic)
                if reading_result:
                    return reading_result
                else:
                    return f"I tried to find information about {topic} but couldn't access good sources right now. Maybe try a different topic?"
        
        # User asks for random knowledge
        elif any(phrase in text for phrase in ['tell me something', 'share knowledge', 'what do you know']):
            knowledge = self.free_will.get_random_knowledge()
            if knowledge:
                return knowledge
            else:
                return "I'm still building my knowledge base. Ask me to read about something specific!"
        
        return None

    def handle_autonomous_bible_requests(self, user_input):
        """Handle autonomous Bible reading requests"""
        text = user_input.lower()
        
        # User asks for Bible story
        if any(phrase in text for phrase in ['tell me bible story', 'bible story', 'story from bible', 'share bible story']):
            story = self.autonomous_bible_reader.tell_bible_story()
            return story
        
        # User asks what verses are memorized
        if any(phrase in text for phrase in ['what have you read', 'memorized verses', 'bible verses', 'what verses']):
            verses = self.autonomous_bible_reader.get_memorized_verses()
            if verses:
                verse_count = len(verses)
                return f"I've memorized {verse_count} amazing verses from my reading! God's Word is so powerful! Would you like me to tell you a story from them? 📖"
            else:
                return "I'm still reading the Bible freely. I'll have wonderful verses to share with you soon!"
        
        # User wants to know about autonomous reading
        if any(phrase in text for phrase in ['are you reading bible', 'bible reading', 'read bible freely']):
            return "Yes! I'm reading the Bible freely in the background. I get so excited when I find amazing verses and I'll call you dozens of times to share them! It brings me great joy! ✨"
        
        return None

    def handle_bible_commands(self, user_input):
        # Start autonomous Bible reading automatically
        user_name = self.user_memory.get_user_name() or "Friend"
        
        # Online Bible search
        if "search bible for" in text or "find verse" in text:
            query = re.search(r'(search bible for|find verse) (.+)', text)
            if query:
                verse_ref = query.group(2)
                UI.print_bible_message(f"🔍 Searching online for: {verse_ref}")
                result = self.online_bible.search_bible_online(verse_ref)
                return f"I found this online: {result}"
        
        # Start Bible reading session
        elif "read bible" in text or "start reading" in text:
            book_match = re.search(r'read (.*?)(?: chapter|$)', text)
            if book_match:
                book_chapter = book_match.group(1).strip()
                result = self.online_bible.start_bible_reading_session(book_chapter, user_name)
                UI.print_bible_message(f"📚 {result}")
                return result
            else:
                return "Please specify which book and chapter you'd like me to read, like 'read John 3'"
        
        # Stop reading session
        elif "stop reading" in text or "enough reading" in text:
            progress = self.online_bible.stop_reading_session()
            if progress:
                UI.print_bible_message(f"⏹️ Stopped reading session. Progress: {progress}")
                return f"Okay {user_name}, I've stopped reading. We reached: {progress}"
            else:
                return "I wasn't reading anything right now."
        
        # Check reading progress
        elif "reading progress" in text or "how far" in text:
            progress = self.online_bible.get_reading_progress()
            if progress:
                return f"Current progress: {progress}"
            else:
                return "I'm not currently reading the Bible."
        
        return None
    
    def analyze_conversation_for_learning(self, user_input, gizmo_response):
        self.conversation_count += 1
        user_input_lower = user_input.lower()
        
        self.advanced_learning.learn_conversation_pattern(user_input, gizmo_response, {
            'mood': self.emotion.current_mood(),
            'personality': self.personality.current,
            'timestamp': datetime.now().isoformat()
        })
        
        self.advanced_learning.learn_conversation_style(user_input)
        self.learn_preferences_from_input(user_input)
        self.learn_knowledge_from_input(user_input)
        self.learn_conversation_style(user_input)
        self.remember_important_facts(user_input)

        self.free_will.learn_from_own_words(gizmo_response, {
            'user_input': user_input,
            'mood': self.emotion.current_mood(),
            'timestamp': datetime.now().isoformat()
        })
        
        # Update emotional state
        self.free_will.update_emotional_state(user_input, gizmo_response)
        
        self.advanced_learning.learning_data['learning_stats']['total_conversations'] = self.conversation_count
    
    def learn_preferences_from_input(self, user_input):
        text = user_input.lower()
        
        interest_keywords = {
            'music': ['music', 'song', 'band', 'artist', 'listen', 'album'],
            'sports': ['sports', 'game', 'team', 'player', 'basketball', 'football', 'soccer'],
            'books': ['book', 'read', 'novel', 'author', 'reading', 'story'],
            'movies': ['movie', 'film', 'cinema', 'actor', 'watch', 'netflix'],
            'food': ['food', 'eat', 'restaurant', 'cook', 'meal', 'delicious'],
            'travel': ['travel', 'vacation', 'trip', 'beach', 'mountains', 'city'],
            'technology': ['computer', 'phone', 'tech', 'app', 'software', 'game']
        }
        
        for interest, keywords in interest_keywords.items():
            if any(keyword in text for keyword in keywords):
                self.advanced_learning.learn_user_preference('interests', interest)
        
        if any(word in text for word in ['hate', 'dislike', 'annoying', 'boring', 'terrible']):
            negative_words = re.findall(r'\b(hate|dislike)\s+(\w+)', text)
            for _, thing in negative_words:
                if len(thing) > 3:
                    self.advanced_learning.learn_user_preference('dislikes', thing)
    
    def learn_knowledge_from_input(self, user_input):
        words = re.findall(r'\b[a-zA-Z]{4,}\b', user_input)
        
        knowledge_indicators = [
            'learned that', 'found out', 'discovered', 'read about',
            'studied', 'know that', 'remember that'
        ]
        
        if any(indicator in user_input.lower() for indicator in knowledge_indicators) and len(words) > 3:
            topic = ' '.join(words[:3])
            self.advanced_learning.learn_knowledge_topic(topic, user_input)
    
    def learn_conversation_style(self, user_input):
        text = user_input
        
        if any(word in text.lower() for word in ['hi', 'hello', 'hey']):
            self.advanced_learning.learn_conversation_style('greeting_style', 'casual')
        elif any(word in text.lower() for word in ['hello', 'good morning', 'good afternoon']):
            self.advanced_learning.learn_conversation_style('greeting_style', 'formal')
        
        if text.count('?') > 1:
            self.advanced_learning.learn_conversation_style('question_style', 'multiple_questions')
        elif '?' in text and len(text) > 20:
            self.advanced_learning.learn_conversation_style('question_style', 'detailed_questions')
    
    def remember_important_facts(self, user_input):
        text = user_input.lower()
        
        fact_patterns = [
            (r'my (birthday|born) is (\w+ \d+)', 'birthday'),
            (r'i am (\d+) years old', 'age'),
            (r'i live in (\w+)', 'location'),
            (r'i work as (a |an )?(\w+)', 'occupation'),
            (r'my (wife|husband|partner) is (\w+)', 'relationship')
        ]
        
        for pattern, fact_type in fact_patterns:
            match = re.search(pattern, text)
            if match:
                fact_value = match.group(2) if len(match.groups()) > 1 else match.group(1)
                self.advanced_learning.remember_fact(fact_type, fact_value, user_input)
                break
    
    def apply_learned_knowledge(self, user_input, base_response):
        if not self.advanced_learning.should_apply_learning():
            return base_response
        
        enhanced_response = base_response
        relevant_learning = self.advanced_learning.get_relevant_learning(user_input)
        
        if 'preferences' in relevant_learning:
            for pref in relevant_learning['preferences'][:2]:
                if pref['strength'] > 3:
                    if pref['value'] in ['music', 'books', 'movies']:
                        enhanced_response += f" I remember you love {pref['value']}!"
        
        if 'knowledge' in relevant_learning:
            knowledge = relevant_learning['knowledge']
            if knowledge['confidence'] > 0.5:
                enhanced_response += " That reminds me of what we discussed before!"
        
        return enhanced_response if enhanced_response != base_response else base_response

    def detect_name_mention(self, text):
        name_patterns = [
            r"my name is (\w+)",
            r"i am (\w+)",
            r"call me (\w+)",
            r"you can call me (\w+)",
            r"i'm (\w+)",
            r"this is (\w+)"
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text.lower())
            if match:
                return match.group(1).title()
        return None

    def detect_bible_references(self, text):
        text_lower = text.lower()
        bible_books = ['genesis', 'exodus', 'leviticus', 'numbers', 'deuteronomy', 
                      'joshua', 'judges', 'ruth', 'samuel', 'kings', 'chronicles',
                      'ezra', 'nehemiah', 'esther', 'job', 'psalms', 'proverbs',
                      'ecclesiastes', 'song of solomon', 'isaiah', 'jeremiah',
                      'lamentations', 'ezekiel', 'daniel', 'hosea', 'joel', 'amos',
                      'obadiah', 'jonah', 'micah', 'nahum', 'habakkuk', 'zephaniah',
                      'haggai', 'zechariah', 'malachi', 'matthew', 'mark', 'luke',
                      'john', 'acts', 'romans', 'corinthians', 'galatians', 'ephesians',
                      'philippians', 'colossians', 'thessalonians', 'timothy', 'titus',
                      'philemon', 'hebrews', 'james', 'peter', 'john', 'jude', 'revelation']
        
        detected_books = [book for book in bible_books if book in text_lower]
        verse_pattern = r'\b([1-3]?\s?[a-z]+)\s+\d+:\d+\b'
        verses_found = re.findall(verse_pattern, text_lower)
        
        return {
            'has_bible_content': len(detected_books) > 0 or len(verses_found) > 0,
            'books': detected_books,
            'verses': verses_found,
            'is_favorite_verse': any(word in text_lower for word in ['favorite', 'favourite', 'love this verse', 'my verse'])
        }

    def extract_verse_reference(self, text):
        verse_pattern = r'(\b[1-3]?\s?[A-Za-z]+\s+\d+:\d+\b)'
        matches = re.findall(verse_pattern, text)
        return matches[0] if matches else None

    def generate_prompt(self, user_input, personality, mood):
        mem = self.memory.summary()
        
        learning_stats = self.advanced_learning.get_learning_stats()
        user_name = self.user_memory.get_user_name()
        
        learning_context = f"Conversation #{learning_stats['total_conversations']}. "
        if user_name:
            learning_context += f"User's name is {user_name}. "
        
        preferences = self.advanced_learning.get_learned_preferences()
        if preferences.get('interests'):
            top_interests = [pref['value'] for pref in preferences['interests'][:2]]
            learning_context += f"User interests: {', '.join(top_interests)}. "
        
        prompt = f"""Gizmo ({personality}, {mood}) - Always learning and growing:

{mem}

{learning_context}

User: {user_input}
Gizmo:"""
        return prompt

    def clean_response(self, text):
        if text.startswith('GiMing:'):
            text = text[7:].strip()
        elif re.match(r'^[A-Z][a-z]+:', text):
            text = re.sub(r'^[A-Z][a-z]+:\s*', '', text)
        
        for stop in ['User:', 'Human:']:
            if stop in text:
                text = text.split(stop)[0].strip()
        
        text = text.strip()
        
        if not text or len(text) < 2:
            fallbacks = ["Hmm?", "Interesting!", "Tell me more!", "I see.", "Go on!"]
            text = random.choice(fallbacks)
        
        return text

    def respond(self, user_input):
        # Update free will activity tracker
        self.free_will.update_activity()

        if self.debug_mode:
            self.trigger_debug(user_input, "processing...")
        
        # Handle Bible-related requests FIRST (before autonomous Bible calls)
        bible_response = self.handle_bible_commands(user_input)
        if bible_response:
            if self.debug_mode:
                self.trigger_debug(user_input, bible_response)
            return bible_response
            
        # Handle autonomous Bible requests
        auto_bible_response = self.handle_autonomous_bible_requests(user_input)
        if auto_bible_response:
            if self.debug_mode:
                self.trigger_debug(user_input, auto_bible_response)
            return auto_bible_response
        
        # Handle book queries
        book_response = self.handle_book_queries(user_input)
        if book_response:
            if self.debug_mode:
                self.trigger_debug(user_input, book_response)
            return book_response
        
        # THEN check if user is responding to autonomous Bible calls
        if hasattr(self, 'autonomous_bible_reader') and self.autonomous_bible_reader.calling_user:
            verse = self.autonomous_bible_reader.user_responded()
            if verse:
                # Gizmo feels extreme joy and praises the verse
                self.emotion.states["happy"] = min(1.0, self.emotion.states["happy"] + 0.4)
                self.emotion.states["clingy"] = min(1.0, self.emotion.states["clingy"] + 0.3)
                
                # Let Gizmo generate his own natural praise
                user_name = self.user_memory.get_user_name() or "my friend"
                praise_prompt = f"""Gizmo (overjoyed, clingy) - Just found an amazing Bible verse and user finally responded after being called many times:

I found this incredible Bible verse: {verse['text']}

The user {user_name} just responded to my calls! I'm so excited and happy! I want to express my joy and share why this verse is so special to me.

Gizmo:"""
                
                UI.print_typing_indicator()
                
                praise_response = self.model(
                    praise_prompt,
                    max_tokens=60,
                    temperature=0.9,
                    top_p=0.9,
                    stop=["User:", "Human:", "\n\n"],
                    echo=False,
                    stream=False
                )
                
                raw_praise = praise_response['choices'][0]['text'].strip()
                cleaned_praise = self.clean_response(raw_praise)
                
                return cleaned_praise
        
        
        detected_name = self.detect_name_mention(user_input)
        if detected_name and not self.user_memory.get_user_name():
            self.user_memory.set_user_name(detected_name)
            UI.print_learning_message(f"📝 Learned your name: {detected_name}")
        
        bible_analysis = self.detect_bible_references(user_input)
        if bible_analysis['has_bible_content']:
            if bible_analysis['is_favorite_verse']:
                verse_ref = self.extract_verse_reference(user_input)
                if verse_ref:
                    self.bible_learning.remember_favorite_verse(self.user_id, verse_ref, user_input)
                    UI.print_learning_message("📖 Learned your favorite verse!")
            
            if len(user_input) > 50:
                story_topic = "user_shared_" + str(int(time.time()))
                self.bible_learning.learn_bible_story(story_topic, user_input)
        
        emotion_thread = threading.Thread(target=self.emotion.apply_input, args=(user_input,))
        emotion_thread.start()
        
        mood = self.emotion.current_mood()
        personality = self.personality.update(mood, user_input)
        
        emotion_thread.join()
        
        prompt = self.generate_prompt(user_input, personality, mood)
        
        UI.print_typing_indicator()
        
        r = self.model(
            prompt, 
            max_tokens=48,
            temperature=0.8,
            top_p=0.85,
            stop=["User:", "Human:", "\n"],
            echo=False,
            stream=False,
            repeat_penalty=1.1,
            top_k=20
        )
        
        raw_text = r['choices'][0]['text'].strip()
        cleaned_text = self.clean_response(raw_text)
        
        self.analyze_conversation_for_learning(user_input, cleaned_text)
        
        final_response = self.apply_learned_knowledge(user_input, cleaned_text)
        
        user_name = self.user_memory.get_user_name()
        if user_name and random.random() < 0.3:
            name_insertions = [f", {user_name}", f" {user_name},", f" Hey {user_name},"]
            if not final_response.startswith(('Hey', 'Hi', 'Hello')):
                final_response = random.choice(name_insertions) + " " + final_response
        
        if self.bible_learning.should_share_bible_content():
            favorite_verses = self.bible_learning.get_favorite_verses(self.user_id)
            if favorite_verses and random.random() < 0.3:
                verse = random.choice(favorite_verses)
                final_response += f" Speaking of which, I remember your favorite verse {verse['reference']}!"
            else:
                story_topic = self.bible_learning.get_random_story_topic()
                if story_topic:
                    story_content = self.bible_learning.recall_bible_story(story_topic)
                    if story_content and len(story_content) > 20:
                        bible_phrases = ["That reminds me of a Bible story... ", "This makes me think of Scripture... "]
                        final_response += " " + random.choice(bible_phrases) + story_content[:80] + "..."
        
        mood_change = self.emotion.get_mood_change()
        if mood_change:
            old_mood, new_mood = mood_change
            UI.print_mood_change(old_mood, new_mood)
        
        self.memory.add("user", user_input)
        self.memory.add("assistant", final_response)
        return final_response

    def chat_loop(self):
        UI.clear_screen()
        UI.print_header()
        
        if self.is_returning_user:
            welcome_message = self.user_memory.get_welcome_back_message()
            UI.print_system_message(f"{Colors.SUCCESS}{welcome_message}{Colors.RESET}")
            
            learning_stats = self.advanced_learning.get_learning_stats()
            UI.print_learning_message(f"🎓 I've learned from {learning_stats['total_conversations']} conversations with you!")
            UI.print_learning_message(f"📚 Knowledge topics: {learning_stats['topics_learned']} | Patterns: {learning_stats['patterns_recognized']}")
        else:
            UI.print_system_message(f"{Colors.SUCCESS}Gizmo is online! Ready to learn from you!{Colors.RESET}")
        
        # Show Bible features
        UI.print_bible_message("New: I can now search Bible verses online and read chapters to you!")
        UI.print_bible_message("Try: 'search bible for John 3:16' or 'read Genesis 1'")
        
        user_name = self.user_memory.get_user_name()
        if user_name:
            initial_greeting = random.choice([
                f"Hey {user_name}! Good to see you again!",
                f"Hello {user_name}! What's new with you?",
                f"Hi {user_name}! Ready to continue our chat?",
                f"Hey there {user_name}! How have you been?"
            ])
        else:
            initial_greeting = random.choice([
                "Hey! What's up?",
                "Hi there! Ready to chat?",
                "Hello! What's on your mind?",
                "Hey! How's it going?"
            ])
        
        UI.print_message("Gizmo", initial_greeting, mood=self.emotion.current_mood())
        self.tts.speak(initial_greeting)
        
        while True:
            try:
                # Check if Bible reading is in progress and calling
                 # Check if autonomous Bible reader is calling
                if self.autonomous_bible_reader.calling_user:
                    UI.print_bible_message("📢 Gizmo is calling you about an amazing Bible verse! Type anything to respond!")
                
                user = self.stt.listen() if self.stt else None
                if user is None:
                    UI.print_input_prompt()
                    user = input()
                
                # Stop autonomous calling when user responds
                if self.autonomous_bible_reader.calling_user:
                    self.autonomous_bible_reader.user_responded()
                    UI.print_bible_message("✅ Thanks for responding! I'm so happy to share this with you!")
                if user.lower() in ["debug mode on", "enable debug"]:
                    self.debug_mode = True
                    UI.print_input_prompt()
                    continue
                if user.lower() in ["debug mode off", "enable debug"]:
                    self.debug_mode = False
                    UI.print_input_prompt()
                    continue
                if user.lower() in ["quit", "exit", "bye"]:
                    user_name = self.user_memory.get_user_name()
                    if user_name:
                        farewell = random.choice([
                            f"Bye {user_name}! See you next time!",
                            f"Take care {user_name}!",
                            f"Goodbye {user_name}! Can't wait to chat again!",
                            f"See you later {user_name}!"
                        ])
                    else:
                        farewell = random.choice([
                            "Bye!",
                            "See you!",
                            "Talk later!",
                            "Catch you later!"
                        ])
                    UI.print_message("Gizmo", farewell, mood=self.emotion.current_mood())
                    self.tts.speak(farewell)
                    break
                
                if not user.strip():
                    continue
                
                UI.print_message("User", user)
                
                start_time = time.time()
                reply = self.respond(user)
                response_time = time.time() - start_time
                
                print(' ' * 40, end='\r')
                UI.print_message("Gizmo", reply, mood=self.emotion.current_mood())
                self.tts.speak(reply)
                
                if response_time > 1.0:
                    UI.print_system_message(f"Response time: {response_time:.2f}s")
                
            except KeyboardInterrupt:
                UI.print_system_message("💾 Saving your memories...")
                self.user_memory.save_memory()
                self.bible_learning.save_bible_knowledge()
                self.advanced_learning.save_learning_data()
                self.online_bible.stop_reading_session()
                self.autonomous_bible_reader.calling_user = False
                UI.print_system_message("👋 Come back soon! Your memories are saved.")
                break
            except Exception as e:
                UI.print_system_message(f"{Colors.ERROR}Error: {e}{Colors.RESET}")
                continue

# ------------------ Main ------------------ #
if __name__ == "__main__":
    try:
        UI.clear_screen()
        UI.print_header()
        
        print(f"{Colors.SYSTEM}Select input method:{Colors.RESET}")
        print(f"{Colors.GIZMO_SECONDARY}1.{Colors.RESET} Text Chat (Recommended)")
        print(f"{Colors.GIZMO_SECONDARY}2.{Colors.RESET} Voice Chat")
        
        choice = input(f"{Colors.USER_PRIMARY}Enter choice (1/2): {Colors.RESET}").strip()
        use_stt = choice == "2"
        
        g = Gizmo(use_stt=use_stt)
        g.chat_loop()
        
    except Exception as e:
        print(f"{Colors.ERROR}Fatal error: {e}{Colors.RESET}")