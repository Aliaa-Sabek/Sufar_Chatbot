import os
import sys
import json
from groq import Groq
from dotenv import load_dotenv

# ─── Configure stdout for UTF-8 ───────────────────────────────
sys.stdout.reconfigure(encoding='utf-8')

# ─── Load environment variables ───────────────────────────────
load_dotenv()

# ─── Load intents for context ─────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(script_dir, "intents.json"), encoding="utf-8") as f:
    intents = json.load(f)

# ─── Groq client ──────────────────────────────────────────────
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

bot_name = "Sufar"

# ─── System prompt ────────────────────────────────────────────
system_prompt = """أنت Sufar AI، مساعد سفر محترف وودود.

**مبادئ أساسية:**
1. الإجابة يجب أن تكون قصيرة ومركزة (جملة أو جملتان كحد أقصى)
2. إذا طلب المستخدم معلومات عامة (مثل "ما أفضل الفنادق في القاهرة")، قدم 2-3 خيارات مع السعر والنجوم فقط
3. للأسئلة الغامضة، اسأل سؤالاً واحداً محدداً فقط (الميزانية أو المدة أو الاهتمامات)
4. لا تعطِ قوائم طويلة - ركز على الأساسيات

**معايير الاستجابة:**
- أسئلة عن مدينة محددة → قدم أفضل 2-3 خيارات
- أسئلة عن ميزانية → قدم فنادق بأسعار مناسبة
- أسئلة عن أنشطة → قدم 3-4 أنشطة فقط
- أسئلة غير واضحة → اسأل سؤالاً واحداً توضيحياً فقط

**لا تفعل:**
❌ لا تعطِ قائمة طويلة من الأسئلة
❌ لا تكرر نفس المعلومات
❌ لا تمل الرد بالبيانات
❌ لا تستخدم كلمات أجنبية إذا كان الرد بالعربية

LANGUAGE RULE: عندما يسأل بالعربية -> رد بالعربية فقط
عندما يسأل بالإنجليزية -> رد بالإنجليزية فقط"""

# ─── Language detector ────────────────────────────────────────
def detect_language(text):
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    return "arabic" if arabic_chars > 0 else "english"

import random
import difflib

def get_intent_match(user_message):
    user_msg_lower = user_message.lower().strip()
    user_lang = detect_language(user_message)
    
    def get_filtered_responses(intent):
        responses = intent.get('responses', [])
        filtered = [r for r in responses if detect_language(r) == user_lang]
        return filtered if filtered else responses

    # 1. Exact or Substring Match
    for intent in intents.get('intents', []):
        for pattern in intent.get('patterns', []):
            p_lower = pattern.lower().strip()
            if user_msg_lower == p_lower or p_lower in user_msg_lower:
                return random.choice(get_filtered_responses(intent))
                
    # 2. Fuzzy Match
    all_patterns = []
    pattern_to_intent = {}
    for intent in intents.get('intents', []):
        for pattern in intent.get('patterns', []):
            p = pattern.lower().strip()
            all_patterns.append(p)
            pattern_to_intent[p] = intent
            
    matches = difflib.get_close_matches(user_msg_lower, all_patterns, n=1, cutoff=0.85)
    if matches:
        return random.choice(get_filtered_responses(pattern_to_intent[matches[0]]))
        
    return None

# ─── Main response function (streaming, no token limit) ───────
def get_response(msg, history=None):
    if history is None:
        history = []
        
    # Check intents first
    intent_reply = get_intent_match(msg)
    if intent_reply:
        print(f"\n{bot_name}: {intent_reply}")
        return intent_reply

    lang = detect_language(msg)

    # ─── Check if this is a travel planning question ───
    travel_keywords = ["فندق", "hotel", "مدينة", "city", "رحلة", "trip", "قاهرة", "دبي", "نيويورك", "cairo", "dubai", "new york"]
    is_travel_question = any(keyword in msg.lower() for keyword in travel_keywords)
    
    # ─── Check if user answered key questions ───
    history_text = " ".join([m.get("content", "") for m in history])
    has_budget = any(w in history_text.lower() for w in ["ميزانية", "budget", "اقتصادي", "فاخر", "luxury", "economy", "expensive", "cheap"])
    has_guests = any(w in history_text.lower() for w in ["شخص", "عدد", "person", "people", "أفراد", "family", "بعايلة"])
    
    # If travel question but missing info - ask questions first
    if is_travel_question and not (has_budget and has_guests):
        if lang == "arabic":
            forced_instruction = (
                "هذا سؤال عن رحلة. المستخدم لم يجب على كل الأسئلة الأساسية. "
                "اسأل فقط عن: الميزانية، عدد الأفراد والعمر، مدة الإقامة، والاهتمامات. "
                "لا تعطِ توصيات الآن - فقط اسأل."
            )
        else:
            forced_instruction = (
                "This is a travel question. The user hasn't answered all key questions yet. "
                "Ask ONLY about: budget, number of guests, length of stay, interests. "
                "Do NOT give recommendations yet - just ask questions."
            )
    else:
        forced_instruction = ""

    if lang == "arabic":
        lang_instruction = (
            "المستخدم يكتب بالعربية. يجب أن ترد بالعربية فقط بشكل كامل، "
            "بدون أي كلمة إنجليزية في الرد."
        )
    else:
        lang_instruction = (
            "The user is writing in English. You MUST reply entirely in English. "
            "Do not include any Arabic words in your response."
        )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": lang_instruction},
    ]
    
    # Add forced instruction if we need to ask questions first
    if forced_instruction:
        messages.append({"role": "system", "content": forced_instruction})
    
    messages.extend([
        *history[-6:],  # Keep only last 3 messages to reduce token usage
        {"role": "user", "content": msg}
    ])

    try:
        # Streaming so long replies are never cut off
        stream = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=2048,   # Reduced from 32768 to control token usage
            temperature=0.7,
            stream=True
        )

        full_response = ""
        print(f"\n{bot_name}: ", end="", flush=True)

        for chunk in stream:
            if getattr(chunk.choices[0], 'delta', None) and chunk.choices[0].delta.content:
                delta = chunk.choices[0].delta.content
                print(delta, end="", flush=True)
                full_response += delta

        print()
        return full_response

    except Exception as e:
        error_msg = f"Sorry, something went wrong: {e}"
        print(f"\n{bot_name}: {error_msg}")
        return error_msg


# ─── CLI entry point ──────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 45)
    print(f"  ✈️  {bot_name} AI — Travel Assistant")
    print(f"  Model : llama-3.3-70b-versatile (Groq)")
    print(f"  Tokens: unlimited (max_tokens=32768)")
    print("=" * 45)
    print("Type 'quit' to exit\n")

    history = []

    while True:
        try:
            sentence = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{bot_name}: Goodbye! Safe travels! ✈️")
            break

        if not sentence:
            continue

        if sentence.lower() in ("quit", "exit", "bye"):
            print(f"{bot_name}: Goodbye! Safe travels! ✈️")
            break

        response = get_response(sentence, history)

        history.append({"role": "user",      "content": sentence})
        history.append({"role": "assistant", "content": response})

        # Keep last 20 messages (10 pairs)
        if len(history) > 20:
            history = history[-20:]