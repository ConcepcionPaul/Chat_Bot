import json
import os
import re
import random

# --- Database Management ---

def load_db(file_path="Papa Bear/papabrain.json"):  
    try:  
        with open(file_path, "r", encoding="utf-8") as f:  
            db = json.load(f)  
    except (FileNotFoundError, json.JSONDecodeError):  
        db = {  
            "topics": {}, "sentiments": {}, "responses": {"fallback": {}},  
            "slang": {}, "knowledge": {}, "history": []  
        }  
    for key in ["topics", "sentiments", "responses", "slang", "knowledge", "history"]:  
        if key not in db:  
            db[key] = [] if key == "history" else {}  
    return db


def save_db(data, file_path="Papa Bear/papabrain.json"):  
    os.makedirs(os.path.dirname(file_path), exist_ok=True)  
    with open(file_path, "w", encoding="utf-8") as f:  
        json.dump(data, f, ensure_ascii=False, indent=2)

# --- NLP and Response Logic ---

def detect_language(msg):  
    msg_lower = msg.lower()
    tagalog_indicators = {'ako', 'ikaw', 'siya', 'kumusta', 'salamat', 'ano', 'bakit', 'paano', 'po', 'opo', 'lang', 'ng', 'sa', 'at', 'ang', 'mga', 'taga'}
    english_indicators = {'i', 'you', 'he', 'she', 'what', 'why', 'how', 'is', 'are', 'the', 'a', 'thanks', 'please', 'hello', 'goodbye'}
    tl_score = sum(1 for word in tagalog_indicators if re.search(rf'\b{word}\b', msg_lower))
    en_score = sum(1 for word in english_indicators if re.search(rf'\b{word}\b', msg_lower))
    return 'tl' if tl_score >= en_score else 'en'


def detect_topic(msg, db):  
    msg_lower = msg.lower()
    for group in ["topics", "slang"]:
        for topic, keywords in db.get(group, {}).items():
            for word in keywords:
                if word.lower() in msg_lower:
                    return topic
    return None


def get_knowledge_response(msg, db):  
    msg_lower = msg.lower()
    results = []
    for pattern, data in db.get("knowledge", {}).items():
        if re.search(re.escape(pattern.lower()), msg_lower, re.IGNORECASE):
            if isinstance(data, dict):
                resp = data.get("response")
                responses = [resp] if isinstance(resp, str) else (resp or [])
                results.extend(responses)
            elif isinstance(data, str):
                results.append(data)
    return results


def get_history_response(msg, db):  
    msg_lower = msg.lower()
    results = []
    for entry in reversed(db.get("history", [])):
        user_msg = entry.get("user", "").lower()
        if user_msg and user_msg in msg_lower:
            bot_resp = entry.get("bot")
            if isinstance(bot_resp, dict):
                bot_resp = bot_resp.get("response")
            results.append(bot_resp)
    return results


def get_language_aware_response(responses, lang):  
    if not responses: return []
    if isinstance(responses, dict):  
        return responses.get(lang) or responses.get('en') or []  
    return responses


def get_slang_response(msg, lang, db):  
    msg_lower = msg.lower()
    slang_data = db.get("responses", {}).get("slang_response", {})
    results = []
    for slang_term, responses in slang_data.items():
        if slang_term.lower() in msg_lower:
            results.extend(get_language_aware_response(responses, lang))
    return results


def get_topic_response(topic, lang, db):  
    topic_responses = db.get("responses", {}).get(topic, {})
    return get_language_aware_response(topic_responses, lang)


# --- Passive Learning Mode ---

def add_passive_learning(original_msg, user_response, db):  
    key = original_msg.lower()
    if key not in db["knowledge"]:
        db["knowledge"][key] = {
            "response": [user_response],
            "sentiment": detect_topic(user_response, db),
            "topic": detect_topic(original_msg, db)
        }
    else:
        entry = db["knowledge"][key]
        existing = entry.get("response")
        if isinstance(existing, str): existing = [existing]
        if user_response not in existing:
            existing.append(user_response)
        entry["response"] = existing

# --- Name Detection ---

def extract_name(text):
    patterns = [
        r"\b(?:i am|i'm|my name is|im)\s+([A-Z][a-z]+)",       # English
        r"\b(?:ako si|ang pangalan ko ay)\s+([A-Z][a-z]+)"  # Tagalog
    ]
    for pat in patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            name_candidate = match.group(1).strip()
            if name_candidate.lower() not in {"sick", "tired", "gay", "okay", "good", "bad"}:
                return name_candidate
    return None

# --- Main Chat Class ---

class PapaBearChat:
    def __init__(self):
        self.db_file = "Papa Bear/papabrain.json"
        self.db = load_db(self.db_file)
        self.pending_learning = None
        self.user_name = None  # <--- In-memory name only

    def get_casual_template(self, msg, lang):
        name = f"{self.user_name}, " if self.user_name else ""
        templates = {
            "tl": [
                f"{name}Ahhh ganun pala! 🤔",
                f"{name}Ayos 'yan ah! 😎",
                f"{name}Gets, so ikaw pala'y {msg}?",
                f"{name}Solid! Ganyan pala trip mo 😄",
                f"{name}Eyy nice! Gawin mo lang 'yan 🔥",
                f"{name}Okay, noted! Pero astig 'to ah: {msg}",
                f"{name}Naks, interesting sagot mo: {msg}"
            ],
            "en": [
                f"{name}Ohh I see! 🤔",
                f"{name}That's cool! 😎",
                f"{name}Gotcha, so you're into {msg}, huh?",
                f"{name}Nice! That's your thing 😄",
                f"{name}Awesome, keep doing that 🔥",
                f"{name}Alright, noted! But that's dope: {msg}",
                f"{name}Interesting answer you got there: {msg}"
            ]
        }
        return random.choice(templates.get(lang, templates["en"]))

    def get_farewell(self, lang):
        farewell = {
            "tl": f"Ingat ka lagi, {self.user_name}! 👋" if self.user_name else "Ingat ka lagi, byeee! 👋",
            "en": f"Take care always, {self.user_name}! 👋" if self.user_name else "Take care always, goodbye! 👋"
        }
        return farewell.get(lang, farewell["en"])

    def process_message(self, msg):
        if not msg.strip():
            return None, None

        # Detect and store name if present
        extracted_name = extract_name(msg)
        if extracted_name:
            self.user_name = extracted_name
            return f"Nice to meet you, {self.user_name}! 😄", None

        # Respond to name questions
        msg_lower = msg.strip().lower()
        name_questions = [
            "what is my name", "do you know my name", "who am i",
            "ano pangalan ko", "alam mo ba pangalan ko", "kilala mo ba ako"
        ]
        if any(q in msg_lower for q in name_questions):
            lang = detect_language(msg)
            if self.user_name:
                return (
                    f"Yes, your name is {self.user_name}! 😄"
                    if lang == "en"
                    else f"Oo naman, {self.user_name} pangalan mo 😄"
                ), None
            else:
                return (
                    "Hmm I don't know yet, what's your name?"
                    if lang == "en"
                    else "Hindi ko pa alam eh, anong pangalan mo?"
                ), None

        lang = detect_language(msg)

        if msg.lower() in ["quit", "exit", "bye", "goodbye", "paalam", "albye"]:
            return self.get_farewell(lang), "exit"

        all_answers = []

        # 1. Learning follow-up
        if self.pending_learning:
            add_passive_learning(self.pending_learning["origin"], msg, self.db)
            bot_reply = self.get_casual_template(msg, lang)
            self.db["history"].append({"user": self.pending_learning["origin"], "bot": msg})
            save_db(self.db, self.db_file)
            self.pending_learning = None
            return bot_reply, None

        # 2. Gather responses from all sources
        all_answers.extend(get_knowledge_response(msg, self.db))
        all_answers.extend(get_history_response(msg, self.db))
        all_answers.extend(get_slang_response(msg, lang, self.db))
        topic = detect_topic(msg, self.db)
        if topic:
            all_answers.extend(get_topic_response(topic, lang, self.db))

        # 3. If no match, trigger learning
        if not all_answers:
            self.pending_learning = {"origin": msg, "asked_back": False}
            learn_prompt = {
                "tl": f"Di ko sure eh, paano ba dapat sumagot sa '{msg}'? 🤔",
                "en": f"Hmm I'm not sure, how should I respond to '{msg}'? 🤔"
            }
            return learn_prompt.get(lang, learn_prompt["en"]), "learn"

        # 4. Dedupe and normalize
        normalized = list({ans.strip() for ans in all_answers if ans and isinstance(ans, str)})
        
        # 5. Choose and possibly ask back
        final = random.choice(normalized)
        if random.random() < 0.4:
            reply = f"{final} How about you, what do you think about '{msg}'?" if lang == 'en' else f"{final} Ikaw, {msg}?"
            self.pending_learning = {"origin": msg, "asked_back": True}
            return reply, None
        else:
            self.db["history"].append({"user": msg, "bot": final})
            save_db(self.db, self.db_file)
            return final, None
