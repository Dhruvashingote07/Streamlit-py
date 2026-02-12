import streamlit as st
import requests
import os
import re
from difflib import get_close_matches
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# -------------------------------
# Spell Checker Class
# -------------------------------
class SimpleSpellChecker:
    def __init__(self):
        # Common misspellings and their corrections
        self.misspellings = {
            # Common typos
            "teh": "the", "recieve": "receive", "occured": "occurred",
            "seperate": "separate", "definately": "definitely", "occassion": "occasion",
            "untill": "until", "wich": "which", "becuase": "because",
            "thier": "their", "wierd": "weird", "accomodate": "accommodate",
            "neccessary": "necessary", "publically": "publicly", "refering": "referring",
            "truely": "truly", "writting": "writing", "bizzare": "bizarre",
            "calender": "calendar", "collegue": "colleague", "comming": "coming",
            "concious": "conscious", "dissapear": "disappear", "embarass": "embarrass",
            "enviroment": "environment", "existance": "existence", "foriegn": "foreign",
            "goverment": "government", "grammer": "grammar", "happend": "happened",
            "immediatly": "immediately", "independant": "independent", "knowlege": "knowledge",
            "mispell": "misspell", "noticable": "noticeable", "nowadays": "nowadays",
            "occured": "occurred", "opportunity": "opportunity", "paralell": "parallel",
            "percent": "percent", "persistant": "persistent", "pharoah": "pharaoh",
            "posession": "possession", "privelege": "privilege", "publically": "publicly",
            "recomend": "recommend", "relevent": "relevant", "rythm": "rhythm",
            "succesful": "successful", "suprise": "surprise", "tommorow": "tomorrow",
            "tounge": "tongue", "truely": "truly", "unfortunatly": "unfortunately",
            "until": "until", "wich": "which", "writting": "writing",
            # Additional common misspellings
            "adress": "address", "beleive": "believe", "concience": "consciousness",
            "dilemma": "dilemma", "eces": "cases", "enviroment": "environment",
            "favourite": "favorite", "fouth": "fourth", "fourty": "forty",
            "freind": "friend", "happend": "happened", "harrass": "harass",
            "hight": "height", "histry": "history", "holliday": "holiday",
            "huge": "huge", "humerous": "humorous", "hypothosis": "hypothesis",
            "intelligence": "intelligence", "intelligible": "intelligible", "irresistable": "irresistible",
            "javascript": "JavaScript", "lenght": "length", "lethal": "lethal",
            "libary": "library", "littel": "little", "mispelled": "misspelled",
            "mistyke": "mistake", "morning": "morning", "notable": "notable",
            "noticable": "noticeable", "offerred": "offered", "officialy": "officially",
            "ommit": "omit", "oneway": "one-way", "ontheotherhand": "on the other hand",
            "opportunity": "opportunity", "oppurtunity": "opportunity", "outragious": "outrageous",
            "overthere": "over there", "ownload": "download", "pante": "pants",
            "paralelly": "parallelly", "paraphenalia": "paraphernalia", "parliment": "parliement",
            "particulary": "particularly", "paticular": "particular", "peculier": "peculiar",
            "permenant": "permanent", "persistant": "persistent", "pharoah": "pharaoh",
            "phsychology": "psychology", "picked": "picked", "playwrite": "playwright",
            "porcupine": "porcupine", "posession": "possession", "posses": "possesses",
            "powerfull": "powerful", "pratice": "practice", "presant": "present",
            "privledge": "privilege", "profesional": "professional", "proffesor": "professor",
            "properley": "properly", "psuedo": "pseudo", "psycology": "psychology",
            "pthyon": "python", "questionaire": "questionnaire", "realy": "really",
            "reccomend": "recommend", "reciept": "receipt", "recognise": "recognize",
            "reccomend": "recommend", "refered": "referred", "refering": "referring",
            "relavant": "relevant", "remeber": "remember", "renewall": "renewal",
            "repectfully": "respectfully", "reponce": "response", "requestion": "question",
            "resaurant": "restaurant", "restraunt": "restaurant", "retribution": "retribution",
            "rythym": "rhythm", "scarry": "scary", "seperate": "separate",
            "sepcification": "specification", "sophmore": "sophomore", "specfic": "specific",
            "succesful": "successful", "succesfully": "successfully", "suprise": "surprise",
            "suprizing": "surprising", "teh": "the", "temparate": "temperate",
            "temptation": "temptation", "tendancy": "tendency", "themselvs": "themselves",
            "theory": "theory", "thier": "their", "tommorow": "tomorrow",
            "tounge": "tongue", "tretment": "treatment", "truely": "truly",
            "understnad": "understand", "undestand": "understand", "unforgetable": "unforgettable",
            "unfortunatley": "unfortunately", "unfortunatly": "unfortunately", "unlikley": "unlikely",
            "usualy": "usually", "vaccum": "vacuum", "varient": "variant",
            "vegitables": "vegetables", "vigilent": "vigilant", "vulnerability": "vulnerability",
            "warrent": "warrant", "weary": "weary", "whcih": "which",
            "wief": "wife", "wierd": "weird", "wiew": "view",
            "wiritng": "writing", "writen": "written", "writting": "writing"
        }
        
        # Common words dictionary for suggestions
        self.common_words = list(set(self.misspellings.values()) | {
            "the", "be", "to", "of", "and", "a", "in", "that", "have", "I",
            "it", "for", "not", "on", "with", "he", "as", "you", "do", "at",
            "this", "but", "his", "by", "from", "they", "we", "say", "her", "she",
            "or", "an", "will", "my", "one", "all", "would", "there", "their", "what",
            "so", "up", "out", "if", "about", "who", "get", "which", "go", "me",
            "when", "make", "can", "like", "time", "no", "just", "him", "know", "take",
            "people", "into", "year", "your", "good", "some", "could", "them", "see",
            "other", "than", "then", "now", "look", "only", "come", "its", "over",
            "think", "also", "back", "after", "use", "two", "how", "our", "work",
            "first", "well", "way", "even", "new", "want", "because", "any", "these",
            "give", "day", "most", "us", "message", "write", "chat", "help", "please",
            "thanks", "hello", "hi", "hey", "question", "answer", "information", "data"
        })
    
    def check_word(self, word):
        """Check if a word is misspelled and return suggestions."""
        word_lower = word.lower()
        
        # Check exact match in common words
        if word_lower in self.common_words:
            return []
        
        # Check in misspellings dictionary
        if word_lower in self.misspellings:
            return [self.misspellings[word_lower]]
        
        # Get close matches
        suggestions = get_close_matches(word_lower, self.common_words, n=3, cutoff=0.6)
        return suggestions
    
    def check_text(self, text):
        """Check entire text for spelling errors and return corrections."""
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        errors = {}
        
        for word in words:
            suggestions = self.check_word(word)
            if suggestions:
                errors[word] = suggestions
        
        return errors
    
    def correct_text(self, text):
        """Correct spelling in text."""
        corrected = text
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        for word in words:
            word_lower = word.lower()
            if word_lower in self.misspellings:
                corrected = re.sub(r'\b' + re.escape(word) + r'\b', self.misspellings[word_lower], corrected, flags=re.IGNORECASE)
        
        return corrected


# Initialize spell checker
spell_checker = SimpleSpellChecker()

# Page configuration with dark theme
st.set_page_config(
    page_title="LM Arena - Modern Chat",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Arena Interface with RGB Effects
st.markdown("""
<style>
    /* Dark theme base */
    .stApp {
        background-color: #0a0a0f;
        background: linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #0a0a0f 100%);
        background-attachment: fixed;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #0d0d15;
        background: linear-gradient(180deg, #0d0d15 0%, #151520 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* ========== RGB COLOR SHIFTING ANIMATIONS ========== */
    
    @keyframes rgb-shift {
        0% {
            color: #ff006e;
            text-shadow: 0 0 10px #ff006e, 0 0 20px #ff006e, 0 0 40px #ff006e;
        }
        33% {
            color: #8338ec;
            text-shadow: 0 0 10px #8338ec, 0 0 20px #8338ec, 0 0 40px #8338ec;
        }
        66% {
            color: #3a86ff;
            text-shadow: 0 0 10px #3a86ff, 0 0 20px #3a86ff, 0 0 40px #3a86ff;
        }
        100% {
            color: #ff006e;
            text-shadow: 0 0 10px #ff006e, 0 0 20px #ff006e, 0 0 40px #ff006e;
        }
    }
    
    @keyframes rgb-border {
        0% {
            border-color: #ff006e;
            box-shadow: 0 0 10px #ff006e, inset 0 0 10px rgba(255, 0, 110, 0.1);
        }
        33% {
            border-color: #8338ec;
            box-shadow: 0 0 10px #8338ec, inset 0 0 10px rgba(131, 56, 236, 0.1);
        }
        66% {
            border-color: #3a86ff;
            box-shadow: 0 0 10px #3a86ff, inset 0 0 10px rgba(58, 134, 255, 0.1);
        }
        100% {
            border-color: #ff006e;
            box-shadow: 0 0 10px #ff006e, inset 0 0 10px rgba(255, 0, 110, 0.1);
        }
    }
    
    @keyframes rgb-glow {
        0% {
            box-shadow: 0 0 5px #ff006e, 0 0 10px #ff006e, 0 0 20px #ff006e;
        }
        33% {
            box-shadow: 0 0 5px #8338ec, 0 0 10px #8338ec, 0 0 20px #8338ec;
        }
        66% {
            box-shadow: 0 0 5px #3a86ff, 0 0 10px #3a86ff, 0 0 20px #3a86ff;
        }
        100% {
            box-shadow: 0 0 5px #ff006e, 0 0 10px #ff006e, 0 0 20px #ff006e;
        }
    }
    
    @keyframes rgb-gradient-text {
        background: linear-gradient(90deg, #ff006e, #8338ec, #3a86ff, #ff006e);
        background-size: 300% 100%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: rgb-shift 3s ease infinite;
    }
    
    /* Enhanced RGB glow text animation */
    @keyframes rgb-glow-text {
        0%, 100% {
            text-shadow: 
                0 0 10px #ff006e,
                0 0 20px #ff006e,
                0 0 30px #ff006e,
                0 0 40px #ff006e,
                0 0 50px #ff006e,
                0 0 60px #ff006e;
        }
        33% {
            text-shadow: 
                0 0 10px #8338ec,
                0 0 20px #8338ec,
                0 0 30px #8338ec,
                0 0 40px #8338ec,
                0 0 50px #8338ec,
                0 0 60px #8338ec;
        }
        66% {
            text-shadow: 
                0 0 10px #3a86ff,
                0 0 20px #3a86ff,
                0 0 30px #3a86ff,
                0 0 40px #3a86ff,
                0 0 50px #3a86ff,
                0 0 60px #3a86ff;
        }
    }
    
    /* ========== RGB LIGHT BAR ANIMATION ========== */
    
    @keyframes rgb-light-flow {
        0% {
            background-position: 0% 50%;
            box-shadow: 0 0 10px #ff006e, 0 0 20px #ff006e, 0 0 30px #ff006e;
        }
        33% {
            background-position: 100% 50%;
            box-shadow: 0 0 10px #8338ec, 0 0 20px #8338ec, 0 0 30px #8338ec;
        }
        66% {
            background-position: 0% 50%;
            box-shadow: 0 0 10px #3a86ff, 0 0 20px #3a86ff, 0 0 30px #3a86ff;
        }
        100% {
            background-position: 100% 50%;
            box-shadow: 0 0 10px #ff006e, 0 0 20px #ff006e, 0 0 30px #ff006e;
        }
    }
    
    @keyframes rgb-light-bar {
        0% {
            left: -100%;
            background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        }
        50% {
            left: 100%;
            background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        }
        100% {
            left: 100%;
            background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        }
    }
    
    @keyframes float {
        0%, 100% {
            transform: translateY(0px);
        }
        50% {
            transform: translateY(-10px);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.7;
        }
    }
    
    @keyframes cloud-appear {
        0% {
            opacity: 0;
            transform: scale(0.5) translateY(20px);
        }
        50% {
            opacity: 1;
            transform: scale(1.1) translateY(-10px);
        }
        100% {
            opacity: 1;
            transform: scale(1) translateY(0);
        }
    }
    
    @keyframes shimmer {
        0% {
            background-position: -200% 0;
        }
        100% {
            background-position: 200% 0;
        }
    }
    
    /* ========== WELCOME SECTION STYLES ========== */
    
    .welcome-section {
        background: linear-gradient(135deg, rgba(13, 13, 21, 0.9) 0%, rgba(26, 26, 46, 0.9) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 40px;
        margin: 20px auto;
        max-width: 800px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    
    .welcome-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        animation: shimmer 2s linear infinite;
        background-size: 200% 100%;
    }
    
    .welcome-title {
        font-size: 3.5rem;
        font-weight: 800;
        margin-bottom: 20px;
        margin-top: 0;
        letter-spacing: 2px;
        text-transform: uppercase;
        position: relative;
        display: inline-block;
        /* Smooth left-to-right Pink → Purple → Blue gradient text */
        background: linear-gradient(90deg, #ff006e, #8338ec, #3a86ff, #ff006e);
        background-size: 200% 100%;
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        text-fill-color: transparent;
        animation: rgb-text-flow 4s ease-in-out infinite;
    }
    
    @keyframes rgb-text-flow {
        0% {
            background-position: 0% 50%;
        }
        50% {
            background-position: 100% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }
    
    /* Decorative line above welcome text */
    .welcome-title::before {
        content: '';
        position: absolute;
        top: -8px;
        left: 50%;
        transform: translateX(-50%);
        width: 150%;
        height: 3px;
        background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        background-size: 200% 100%;
        border-radius: 2px;
        box-shadow: 
            0 0 10px #ff006e,
            0 0 20px #8338ec,
            0 0 30px #3a86ff;
        animation: rgb-line-flow 3s linear infinite;
    }
    
    @keyframes rgb-line-flow {
        0% {
            background-position: 0% 50%;
        }
        100% {
            background-position: 200% 50%;
        }
    }
    
    /* Decorative line below welcome text */
    .welcome-title::after {
        content: '';
        position: absolute;
        bottom: -8px;
        left: 50%;
        transform: translateX(-50%);
        width: 150%;
        height: 3px;
        background: linear-gradient(90deg, transparent, #ff006e, #8338ec, #3a86ff, #ff006e, transparent);
        background-size: 200% 100%;
        border-radius: 2px;
        box-shadow: 
            0 0 10px #ff006e,
            0 0 20px #8338ec,
            0 0 30px #3a86ff;
        animation: rgb-line-flow 3s linear infinite reverse;
    }
    
    /* RGB Light Bar - glowing RGB effect below welcome title */
    .rgb-light-bar {
        position: relative;
        height: 6px;
        width: 100%;
        margin: 50px auto 30px;
        max-width: 600px;
        background: linear-gradient(90deg, #ff006e, #8338ec, #3a86ff, #ff006e);
        background-size: 300% 100%;
        border-radius: 3px;
        overflow: hidden;
        box-shadow: 
            0 0 15px #ff006e,
            0 0 30px #8338ec,
            0 0 45px #3a86ff;
        animation: rgb-light-flow 3s ease-in-out infinite;
    }
    
    .rgb-light-bar::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 50%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.8), rgba(255, 255, 255, 0.4), transparent);
        animation: rgb-light-bar 2s ease-in-out infinite;
    }
    
    .arena-brand {
        font-size: 1.2rem;
        font-weight: 600;
        color: #888;
        margin-bottom: 30px;
        display: inline-block;
    }
    
    /* Cloud popup styles */
    .cloud-popup {
        position: relative;
        display: inline-block;
        margin: 20px auto;
        animation: cloud-appear 1s ease-out forwards, float 3s ease-in-out infinite 1s;
        opacity: 0;
    }
    
    .cloud-svg {
        width: 120px;
        height: 80px;
        filter: drop-shadow(0 10px 30px rgba(131, 56, 236, 0.4));
    }
    
    .cloud-inner {
        animation: pulse 2s ease-in-out infinite;
    }
    
    /* ========== MODEL SELECTION AREA ========== */
    
    .model-section {
        background: linear-gradient(135deg, rgba(13, 13, 21, 0.95) 0%, rgba(26, 26, 46, 0.95) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin: 20px auto;
        max-width: 900px;
    }
    
    .model-section-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #fff;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .model-section-title span {
        animation: rgb-shift 3s ease infinite;
    }
    
    .category-container {
        margin-bottom: 24px;
    }
    
    .category-header {
        font-size: 1rem;
        font-weight: 600;
        color: #888;
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .category-header.free {
        color: #3a86ff;
    }
    
    .category-header.paid {
        color: #ff006e;
    }
    
    /* Model cards grid */
    .models-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
        gap: 12px;
        max-height: 400px;
        overflow-y: auto;
        padding-right: 8px;
    }
    
    .models-grid::-webkit-scrollbar {
        width: 6px;
    }
    
    .models-grid::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 3px;
    }
    
    .models-grid::-webkit-scrollbar-thumb {
        background: rgba(131, 56, 236, 0.5);
        border-radius: 3px;
    }
    
    /* Model card with RGB effects */
    .model-card-rgb {
        background: linear-gradient(135deg, rgba(30, 30, 45, 0.8) 0%, rgba(20, 20, 35, 0.8) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 16px;
        cursor: pointer;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .model-card-rgb::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: linear-gradient(90deg, #ff006e, #8338ec, #3a86ff, #ff006e);
        background-size: 200% 100%;
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .model-card-rgb:hover {
        transform: translateY(-2px);
        border-color: rgba(131, 56, 236, 0.5);
        box-shadow: 0 8px 25px rgba(131, 56, 236, 0.2);
    }
    
    .model-card-rgb:hover::before {
        opacity: 1;
        animation: shimmer 1.5s linear infinite;
    }
    
    /* Spell Checker Styles */
    .spell-check-container {
        animation: rgb-border 4s ease infinite;
    }
    
    .spell-check-container:hover {
        box-shadow: 0 0 20px rgba(131, 56, 236, 0.3);
    }
    
    /* Suggestion button styles */
    .stButton > button {
        background: linear-gradient(135deg, rgba(131, 56, 236, 0.2) 0%, rgba(58, 134, 255, 0.2) 100%);
        border: 1px solid rgba(131, 56, 236, 0.4);
        border-radius: 8px;
        color: #fff;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(131, 56, 236, 0.4) 0%, rgba(58, 134, 255, 0.4) 100%);
        border-color: rgba(131, 56, 236, 0.6);
        box-shadow: 0 0 15px rgba(131, 56, 236, 0.4);
    }
    
    .model-card-rgb.selected {
        border-color: #3a86ff;
        animation: rgb-border 3s ease infinite;
        box-shadow: 0 0 20px rgba(58, 134, 255, 0.3);
    }
    
    .model-card-rgb.selected::before {
        opacity: 1;
        animation: shimmer 1s linear infinite;
    }
    
    .model-name {
        font-size: 0.95rem;
        font-weight: 600;
        color: #fff;
        margin: 0 0 6px 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    .model-provider {
        font-size: 0.8rem;
        color: #666;
        margin: 0 0 8px 0;
    }
    
    .model-badges {
        display: flex;
        gap: 6px;
        flex-wrap: wrap;
    }
    
    .badge-rgb {
        font-size: 0.7rem;
        padding: 3px 8px;
        border-radius: 12px;
        font-weight: 500;
    }
    
    .badge-rgb.free {
        background: rgba(58, 134, 255, 0.15);
        color: #3a86ff;
        border: 1px solid rgba(58, 134, 255, 0.3);
    }
    
    .badge-rgb.paid {
        background: rgba(255, 0, 110, 0.15);
        color: #ff006e;
        border: 1px solid rgba(255, 0, 110, 0.3);
    }
    
    .badge-rgb.vision {
        background: rgba(131, 56, 236, 0.15);
        color: #8338ec;
        border: 1px solid rgba(131, 56, 236, 0.3);
    }
    
    .badge-rgb.reasoning {
        background: rgba(58, 134, 255, 0.15);
        color: #3a86ff;
        border: 1px solid rgba(58, 134, 255, 0.3);
    }
    
    /* ========== RGB BUTTON STYLES ========== */
    
    .stButton > button.rgb-button {
        background: linear-gradient(135deg, rgba(131, 56, 236, 0.2) 0%, rgba(58, 134, 255, 0.2) 100%);
        border: 1px solid rgba(131, 56, 236, 0.5);
        border-radius: 10px;
        color: #fff;
        font-weight: 600;
        padding: 12px 24px;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button.rgb-button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s ease;
    }
    
    .stButton > button.rgb-button:hover {
        border-color: #8338ec;
        box-shadow: 0 0 20px rgba(131, 56, 236, 0.4);
        transform: translateY(-2px);
    }
    
    .stButton > button.rgb-button:hover::before {
        left: 100%;
    }
    
    /* ========== SIDEBAR STYLES ========== */
    
    .sidebar-btn-rgb {
        background: linear-gradient(135deg, rgba(30, 30, 45, 0.8) 0%, rgba(20, 20, 35, 0.8) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 14px 18px;
        margin: 6px 0;
        cursor: pointer;
        transition: all 0.3s ease;
        color: #ccc;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .sidebar-btn-rgb:hover {
        border-color: rgba(131, 56, 236, 0.5);
        background: linear-gradient(135deg, rgba(131, 56, 236, 0.2) 0%, rgba(58, 134, 255, 0.2) 100%);
        color: #fff;
        transform: translateX(4px);
        animation: rgb-glow 2s ease infinite;
    }
    
    .sidebar-header-rgb {
        color: #888;
        font-weight: 600;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 20px 0 12px 0;
        padding-bottom: 8px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Chat container */
    .chat-container-rgb {
        max-height: calc(100vh - 200px);
        overflow-y: auto;
        padding-bottom: 100px;
        scroll-behavior: smooth;
    }
    
    /* Chat message styling */
    .chat-message-rgb {
        background: rgba(30, 30, 45, 0.6);
        border-radius: 16px;
        padding: 16px 20px;
        margin: 10px 0;
        border-left: 3px solid;
        animation: rgb-border 4s ease infinite;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Main title */
    .main-title-rgb {
        font-size: 1.4rem;
        font-weight: 700;
        background: linear-gradient(90deg, #ff006e, #8338ec, #3a86ff);
        background-size: 200% 100%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: shimmer 2s linear infinite;
        margin: 0;
    }
    
    /* Welcome model text */
    .welcome-model {
        font-size: 1.1rem;
        color: #888;
        margin: 10px 0;
    }
    
    .welcome-model span {
        color: #3a86ff;
        font-weight: 600;
        animation: rgb-shift 3s ease infinite;
    }
    
    /* Selection indicator */
    .selected-indicator {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: linear-gradient(135deg, #ff006e, #8338ec);
        animation: pulse 1.5s ease-in-out infinite;
        flex-shrink: 0;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(30, 30, 45, 0.5);
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 10px 20px;
        color: #888;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        border-color: rgba(131, 56, 236, 0.5);
        color: #fff;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(131, 56, 236, 0.3) 0%, rgba(58, 134, 255, 0.3) 100%);
        border-color: #8338ec;
        color: #fff;
    }
    
    /* Input styling */
    .stChatInput input {
        background: rgba(30, 30, 45, 0.8) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: #fff !important;
    }
    
    .stChatInput input:focus {
        border-color: #8338ec !important;
        box-shadow: 0 0 15px rgba(131, 56, 236, 0.3) !important;
    }
    
    /* ========== INPUT BOX RGB STYLES ========== */
    
    /* Selectbox (dropdown) styling with RGB effects */
    .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(30, 30, 50, 0.9) !important;
        border: 1px solid rgba(131, 56, 236, 0.4) !important;
        border-radius: 12px !important;
        color: #fff !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox div[data-baseweb="select"]:hover > div {
        border-color: rgba(131, 56, 236, 0.7) !important;
        box-shadow: 0 0 15px rgba(131, 56, 236, 0.3) !important;
    }
    
    .stSelectbox div[data-baseweb="select"] > div:focus-within {
        border-color: #8338ec !important;
        box-shadow: 0 0 20px rgba(131, 56, 236, 0.4) !important;
    }
    
    /* Dropdown menu popup styling */
    .stSelectbox div[data-baseweb="popover"] ul {
        background: rgba(20, 20, 35, 0.98) !important;
        border: 1px solid rgba(131, 56, 236, 0.3) !important;
        border-radius: 12px !important;
        box-shadow: 0 0 30px rgba(131, 56, 236, 0.2) !important;
    }
    
    .stSelectbox div[data-baseweb="popover"] ul li {
        color: #ccc !important;
        background: transparent !important;
    }
    
    .stSelectbox div[data-baseweb="popover"] ul li:hover {
        background: rgba(131, 56, 236, 0.2) !important;
    }
    
    .stSelectbox div[data-baseweb="popover"] ul li[aria-selected="true"] {
        background: rgba(131, 56, 236, 0.3) !important;
        color: #fff !important;
    }
    
    /* Text input styling */
    .stTextInput input {
        background: rgba(30, 30, 50, 0.9) !important;
        border: 1px solid rgba(131, 56, 236, 0.4) !important;
        border-radius: 12px !important;
        color: #fff !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput input:focus {
        border-color: #8338ec !important;
        box-shadow: 0 0 15px rgba(131, 56, 236, 0.3) !important;
    }
    
    /* Slider styling */
    .stSlider div[data-baseweb="slider"] {
        background: rgba(30, 30, 50, 0.8) !important;
    }
    
    .stSlider div[data-baseweb="slider"] div[role="slider"] {
        background: linear-gradient(135deg, #ff006e, #8338ec, #3a86ff) !important;
        box-shadow: 0 0 10px rgba(131, 56, 236, 0.5) !important;
        border: none !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(30, 30, 45, 0.5) !important;
        border-radius: 8px !important;
        color: #ccc !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(131, 56, 236, 0.2) !important;
    }
    
    /* Loading spinner */
    .loading-rgb {
        width: 40px;
        height: 40px;
        border: 3px solid rgba(255, 255, 255, 0.1);
        border-top-color: #8338ec;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Empty state */
    .empty-state-rgb {
        text-align: center;
        padding: 40px 20px;
        color: #666;
    }
    
    .empty-state-rgb svg {
        width: 60px;
        height: 60px;
        margin-bottom: 16px;
        opacity: 0.5;
    }
    
    .empty-state-rgb p {
        font-size: 0.9rem;
    }
    
    /* Smooth flowing RGB gradient border for chat input */
    .stChatInput {
        position: relative;
    }
    
    .stChatInput input {
        background: rgba(30, 30, 50, 0.9) !important;
        border-radius: 16px !important;
        transition: all 0.3s ease !important;
    }
    
    /* Smooth RGB gradient border overlay */
    .stChatInput::before {
        content: '';
        position: absolute;
        top: -2px;
        left: -2px;
        right: -2px;
        bottom: -2px;
        background: linear-gradient(
            45deg, 
            rgba(255, 0, 110, 0.6), 
            rgba(131, 56, 236, 0.6), 
            rgba(58, 134, 255, 0.6),
            rgba(6, 214, 160, 0.6),
            rgba(255, 0, 110, 0.6)
        );
        background-size: 400% 400%;
        border-radius: 18px;
        z-index: -1;
        animation: smooth-rgb-flow 4s ease infinite;
        filter: blur(4px);
        opacity: 0.5;
    }
    
    @keyframes smooth-rgb-flow {
        0% {
            background-position: 0% 50%;
        }
        25% {
            background-position: 50% 50%;
        }
        50% {
            background-position: 100% 50%;
        }
        75% {
            background-position: 50% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }
    
    .stChatInput input:focus {
        box-shadow: 
            inset 0 0 30px rgba(131, 56, 236, 0.15),
            0 0 40px rgba(58, 134, 255, 0.25),
            0 0 60px rgba(255, 0, 110, 0.15) !important;
        animation: smooth-rgb-flow 4s ease infinite !important;
    }
    
    /* Typing indicator - smoother glow effect */
    .stChatInput input[data-state="typing"] {
        box-shadow: 
            0 0 25px rgba(131, 56, 236, 0.4),
            0 0 50px rgba(58, 134, 255, 0.25),
            0 0 75px rgba(255, 0, 110, 0.15) !important;
        animation: smooth-rgb-flow 2s ease-in-out infinite !important;
    }
    
    @keyframes typing-glow {
        0%, 100% {
            box-shadow: 
                0 0 20px rgba(255, 0, 110, 0.5),
                0 0 40px rgba(255, 0, 110, 0.3),
                0 0 60px rgba(131, 56, 236, 0.2) !important;
        }
        50% {
            box-shadow: 
                0 0 30px rgba(131, 56, 236, 0.6),
                0 0 50px rgba(131, 56, 236, 0.4),
                0 0 70px rgba(58, 134, 255, 0.3) !important;
        }
    }
    
    @keyframes chat-input-rgb-border {
        0% {
            border-color: rgba(255, 0, 110, 0.5);
            box-shadow: 
                inset 0 0 10px rgba(255, 0, 110, 0.1),
                0 0 15px rgba(255, 0, 110, 0.2),
                0 0 25px rgba(255, 0, 110, 0.15);
        }
        33% {
            border-color: rgba(131, 56, 236, 0.5);
            box-shadow: 
                inset 0 0 10px rgba(131, 56, 236, 0.15),
                0 0 20px rgba(131, 56, 236, 0.25),
                0 0 35px rgba(131, 56, 236, 0.2);
        }
        66% {
            border-color: rgba(58, 134, 255, 0.5);
            box-shadow: 
                inset 0 0 15px rgba(58, 134, 255, 0.15),
                0 0 25px rgba(58, 134, 255, 0.3),
                0 0 45px rgba(58, 134, 255, 0.25);
        }
        100% {
            border-color: rgba(255, 0, 110, 0.5);
            box-shadow: 
                inset 0 0 10px rgba(255, 0, 110, 0.1),
                0 0 15px rgba(255, 0, 110, 0.2),
                0 0 25px rgba(255, 0, 110, 0.15);
        }
    }
    
    /* Chat input focus state */
    .stChatInput input:focus {
        border-color: rgba(58, 134, 255, 0.8) !important;
        box-shadow: 
            inset 0 0 20px rgba(58, 134, 255, 0.2),
            0 0 30px rgba(131, 56, 236, 0.4),
            0 0 50px rgba(255, 0, 110, 0.3) !important;
        animation: none !important;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .welcome-title {
            font-size: 2rem;
        }
        
        .models-grid {
            grid-template-columns: 1fr;
        }
        
        .welcome-section {
            padding: 24px;
            margin: 10px;
        }
    }
</style>
""", unsafe_allow_html=True)

# Helper function to truncate text
def truncate_for_preview(text, max_length=100):
    """Truncate text with ellipsis if too long"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

# Helper function to load welcome.html content
def load_welcome_html():
    """Load and return the welcome.html file content"""
    try:
        import os
        welcome_path = os.path.join(os.path.dirname(__file__), "welcome.html")
        with open(welcome_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        # File doesn't exist - use fallback content silently
        return ""  # Return empty string, will show the inline welcome content
    except Exception as e:
        # Silently handle other errors
        return ""  # Return empty string, will show the inline welcome content

# Helper function to get first sentence
def get_first_sentence(text):
    """Extract only the first sentence from text"""
    if not text:
        return ""
    match = re.search(r'[.!?]', text)
    if match:
        return text[:match.end()].strip()
    return text[:100] + "..." if len(text) > 100 else text

# Helper function to extract provider from model ID
def extract_provider(model_id):
    """Extract provider name from model ID"""
    if '/' in model_id:
        return model_id.split('/')[0].title()
    return "Unknown"

# Helper function to determine model capabilities
def get_model_capabilities(model_id):
    """Determine model capabilities based on model ID patterns"""
    capabilities = []
    model_lower = model_id.lower()
    
    if any(kw in model_lower for kw in ['vision', 'vl', 'visual', 'image', 'gpt-4o', 'claude-3-opus', 'claude-3-sonnet', 'gemini']):
        capabilities.append({'type': 'vision', 'label': 'Vision'})
    
    if any(kw in model_lower for kw in ['reasoning', 'thinking', 'o1', 'o3', 'claude-3-opus']):
        capabilities.append({'type': 'reasoning', 'label': 'Reasoning'})
    
    context_match = re.search(r'(\d+)k', model_lower)
    if context_match:
        capabilities.append({'type': 'context', 'label': f'{context_match.group(1)}K'})
    
    return capabilities

# -------------------------------
# Model List (Dynamic Fetch)
# -------------------------------
@st.cache_data(ttl=3600)
def get_models():
    """Fetch models from OpenRouter API"""
    try:
        url = "https://openrouter.ai/api/v1/models"
        response = requests.get(url, timeout=10)
        data = response.json()

        free_models = []
        paid_models = []
        seen_model_ids = set()  # Track seen model IDs to avoid duplicates

        for model in data.get("data", []):
            model_id = model["id"]
            
            # Skip duplicate model IDs
            if model_id in seen_model_ids:
                continue
            seen_model_ids.add(model_id)
            
            pricing = model.get("pricing", {})
            prompt_cost = float(pricing.get("prompt", 0) or 0)
            completion_cost = float(pricing.get("completion", 0) or 0)

            model_info = {
                'id': model_id,
                'name': model_id.split('/')[-1] if '/' in model_id else model_id,
                'provider': extract_provider(model_id),
                'capabilities': get_model_capabilities(model_id)
            }
            
            if prompt_cost == 0 and completion_cost == 0:
                free_models.append(model_info)
            else:
                paid_models.append(model_info)

        return sorted(free_models, key=lambda x: x['name']), sorted(paid_models, key=lambda x: x['name'])
    except Exception as e:
        st.error(f"Error fetching models: {e}")
        return [], []

# -------------------------------
# Session State Initialization
# -------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = {}
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "temporary_mode" not in st.session_state:
    st.session_state.temporary_mode = False
if "selected_model" not in st.session_state:
    st.session_state.selected_model = None
if "selected_model_2" not in st.session_state:
    st.session_state.selected_model_2 = None
if "model_type_filter" not in st.session_state:
    st.session_state.model_type_filter = "Free"
if "welcome_dismissed" not in st.session_state:
    st.session_state.welcome_dismissed = False
if "has_started_chat" not in st.session_state:
    st.session_state.has_started_chat = False

# -------------------------------
# Sidebar - Top Section
# -------------------------------
with st.sidebar:
    st.markdown('<p class="main-title-rgb">⚡ LM Arena</p>', unsafe_allow_html=True)
    
    st.markdown("###")
    
    # New Chat Button with RGB effect
    if st.button("✨ New Chat", use_container_width=True, type="primary"):
        st.session_state.current_session_id = None
        st.session_state.messages = []
        st.session_state.temporary_mode = False
        st.session_state.welcome_dismissed = False  # Reset welcome to show again
        st.session_state.has_started_chat = False  # Reset chat started flag
        st.rerun()
    
    # Temporary Chat Button
    if st.button("🕐 Temporary Chat", use_container_width=True, type="secondary"):
        st.session_state.current_session_id = None
        st.session_state.messages = []
        st.session_state.temporary_mode = True
        st.rerun()
    
    # Show temporary mode indicator
    if st.session_state.temporary_mode:
        st.markdown('<p class="welcome-model" style="margin-top: 8px;">🕐 Temporary Mode - Conversations won\'t be saved</p>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========== MODEL SELECTION SECTION ==========
    st.markdown('<p class="sidebar-header-rgb">🤖 Select Model</p>', unsafe_allow_html=True)
    
    # Fetch models
    with st.spinner("Loading models..."):
        free_models, paid_models = get_models()
    
    # ========== SINGLE DROPDOWN WITH FILTER ==========
    # Model filter options
    model_filter = st.selectbox(
        "Model Type",
        options=["All", "Free", "Paid"],
        index=0,
        key="dropdown_type",
        label_visibility="visible"
    )
    
    # Determine models based on filter
    if model_filter == "Free":
        available_models = free_models
    elif model_filter == "Paid":
        available_models = paid_models
    else:
        available_models = free_models + paid_models
    
    # Single dropdown for model selection
    if available_models:
        model_options = [m['id'] for m in available_models]
        default_idx = 0
        if st.session_state.get('selected_model') and st.session_state.selected_model in model_options:
            default_idx = model_options.index(st.session_state.selected_model)
        
        selected_model = st.selectbox(
            "Choose Model",
            options=model_options,
            index=default_idx,
            key="model_dropdown",
            label_visibility="visible"
        )
        
        # Store the selected model
        if selected_model:
            st.session_state.selected_model = selected_model
    else:
        st.markdown('<p class="empty-state-rgb"><p>No models available</p></p>', unsafe_allow_html=True)
        st.session_state.selected_model = None
    
    # Selected model display
    if st.session_state.selected_model:
        model_name = st.session_state.selected_model.split('/')[-1] if '/' in st.session_state.selected_model else st.session_state.selected_model
        st.markdown(f'''
        <div class="model-card-rgb selected" style="margin-top: 12px;">
            <div class="model-name">✓ {model_name}</div>
            <div class="model-provider">Model Selected</div>
        </div>
        ''', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Inference Parameters Section
    st.markdown('<p class="sidebar-header-rgb">⚙️ Inference Parameters</p>', unsafe_allow_html=True)
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Controls response randomness"
    )
    
    max_tokens = st.slider(
        "Max Tokens",
        min_value=100,
        max_value=4000,
        value=500,
        step=100,
        help="Maximum number of tokens in response"
    )
    

    
    # Chat History Section
    st.markdown('<p class="sidebar-header-rgb">📁 View Conversations</p>', unsafe_allow_html=True)
    
    if not st.session_state.temporary_mode and st.session_state.chat_sessions:
        for session_id, session_data in list(st.session_state.chat_sessions.items())[:10]:
            if session_data.get("messages"):
                first_msg = session_data["messages"][0]["content"]
                preview = truncate_for_preview(first_msg, 35)
                
                col1, col2 = st.columns([1, 0.15])
                with col1:
                    if st.button(f"💬 {preview}", key=f"session_{session_id}", help=first_msg):
                        st.session_state.current_session_id = session_id
                        st.session_state.messages = session_data["messages"]
                        st.rerun()
                with col2:
                    if st.button("×", key=f"delete_{session_id}", help="Delete"):
                        del st.session_state.chat_sessions[session_id]
                        if st.session_state.current_session_id == session_id:
                            st.session_state.current_session_id = None
                            st.session_state.messages = []
                        st.rerun()
    else:
        st.markdown('<p class="empty-state-rgb"><p>No saved conversations</p></p>', unsafe_allow_html=True)
    
    # Clear chat button
    if st.session_state.messages:
        st.markdown("---")
        if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
            if st.session_state.current_session_id and not st.session_state.temporary_mode:
                if st.session_state.current_session_id in st.session_state.chat_sessions:
                    st.session_state.chat_sessions[st.session_state.current_session_id]["messages"] = []
            st.session_state.messages = []
            st.rerun()

# -------------------------------
# Welcome Section with RGB Effects - Only Animated Cloud Popup
# -------------------------------

# Show welcome screen when no messages and not dismissed
if not st.session_state.messages and not st.session_state.welcome_dismissed:
    # Load and display welcome.html content
    welcome_html_content = load_welcome_html()
    
    if welcome_html_content:
        st.markdown(welcome_html_content, unsafe_allow_html=True)
    else:
        # Fallback inline welcome content when welcome.html is not found
        st.markdown('''
        <div class="welcome-section">
            <h2 class="welcome-title">⚡Welcome To Next-Gen AI Model Arena</h2>
            <div class="rgb-light-bar"></div>
            <p class="arena-brand">Next-Gen AI Model Arena</p>
            <p class="welcome-model">Select a model from the <span>sidebar</span> to begin chatting</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # JavaScript to hide welcome when chat input is focused
    st.markdown('''
    <script>
        // Wait for DOM to be ready
        document.addEventListener('DOMContentLoaded', function() {
            // Find chat input and add focus event listener
            const chatInput = document.querySelector('.stChatInput input');
            if (chatInput) {
                chatInput.addEventListener('focus', function() {
                    // Set query param to dismiss welcome
                    const url = new URL(window.location);
                    url.searchParams.set('dismiss_welcome', 'true');
                    window.history.pushState({}, '', url);
                    // Trigger rerun
                    window.location.reload();
                });
            }
        });
    </script>
    ''', unsafe_allow_html=True)
    
    # Handle dismiss welcome via query params
    if st.query_params.get('dismiss_welcome') == 'true':
        st.session_state.welcome_dismissed = True
        st.query_params.clear()
        st.rerun()



        
elif not st.session_state.messages and (st.session_state.welcome_dismissed or st.session_state.has_started_chat):
    # After user has started chatting or dismissed welcome, show empty chat state
    st.markdown('''
    <div class="chat-container-rgb">
        <div class="empty-state-rgb">
            <p>Start a conversation by typing a message below.</p>
        </div>
    </div>
    ''', unsafe_allow_html=True)

else:
    st.markdown('<div class="chat-container-rgb">', unsafe_allow_html=True)
    
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    st.markdown('</div>', unsafe_allow_html=True)

prompt = st.chat_input("Type a message...", key="chat_input")

# JavaScript for input typing effects
st.markdown("""
<script>
// Add typing effect to chat input - Multiple selector attempts
function addTypingEffect() {
    // Try multiple selectors for different Streamlit versions
    const selectors = [
        '.stChatInput input',
        '[data-testid="stChatInput"] input',
        '.st-chat-input input',
        '.chat-input-container input'
    ];
    
    let chatInput = null;
    for (const selector of selectors) {
        chatInput = document.querySelector(selector);
        if (chatInput) break;
    }
    
    if (chatInput) {
        console.log('Chat input found:', chatInput);
        
        chatInput.addEventListener('input', function() {
            this.setAttribute('data-state', 'typing');
            clearTimeout(window.typingTimeout);
            window.typingTimeout = setTimeout(() => {
                this.removeAttribute('data-state');
            }, 2000);
        });
        
        chatInput.addEventListener('focus', function() {
            this.setAttribute('data-state', 'typing');
        });
        
        chatInput.addEventListener('blur', function() {
            this.removeAttribute('data-state');
        });
    } else {
        console.log('Chat input not found, retrying...');
        // Retry after delay
        setTimeout(addTypingEffect, 500);
    }
}

// Run when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addTypingEffect);
} else {
    addTypingEffect();
}

// Retry on load
window.addEventListener('load', addTypingEffect);
setTimeout(addTypingEffect, 1000);
// Also retry after Streamlit reruns
setInterval(addTypingEffect, 2000);
</script>
""", unsafe_allow_html=True)


if prompt:
    if not st.session_state.selected_model:
        st.error("Please select a model from the sidebar first!")
        st.stop()
    
    # Use the selected model
    selected_model = st.session_state.selected_model
    
    # Mark that user has started chatting
    st.session_state.has_started_chat = True
    
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    if not st.session_state.temporary_mode and not st.session_state.current_session_id:
        import uuid
        st.session_state.current_session_id = str(uuid.uuid4())[:8]
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "LM Arena",
    }
    
    payload = {
        "model": selected_model,
        "messages": st.session_state.messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    
    with st.spinner("Thinking..."):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                st.error(f"API Error: {response.status_code}")
                with st.expander("Debug Info"):
                    st.code(response.text)
                st.stop()
            
            result = response.json()
            
            if "error" in result:
                st.error(f"API Error: {result['error']}")
                st.stop()
            
            if "choices" not in result or not result["choices"]:
                st.error("Unexpected API response")
                st.stop()
            
            reply = result["choices"][0]["message"]["content"]
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })
            
            if not st.session_state.temporary_mode and st.session_state.current_session_id:
                st.session_state.chat_sessions[st.session_state.current_session_id] = {
                    "messages": st.session_state.messages.copy()
                }
            
            with st.chat_message("assistant"):
                st.markdown(reply)
                
        except requests.exceptions.Timeout:
            st.error("Request timed out. Please try again.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

# -------------------------------
# Save chat sessions
# -------------------------------
if st.session_state.messages and not st.session_state.temporary_mode:
    if st.session_state.current_session_id:
        st.session_state.chat_sessions[st.session_state.current_session_id] = {
            "messages": st.session_state.messages.copy()
        }
