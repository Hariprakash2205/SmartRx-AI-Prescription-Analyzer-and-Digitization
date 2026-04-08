# prescriptions/assistant/multilingual_chat.py

def detect_language(message):
    # Simple language detection
    if any(ch in message for ch in ["வ", "ண", "ழ", "க"]):
        return "ta"
    if any(ch in message for ch in ["न", "ह", "द", "क"]):
        return "hi"
    return "en"


def detect_intent(message):
    msg = message.lower()

    if any(w in msg for w in ["hello", "hi", "hey"]):
        return "GREETING"

    if any(w in msg for w in ["medicine", "tablet", "drug", "pill", "use", "used for"]):
        return "MEDICINE_INFO"

    if any(w in msg for w in ["side effect", "effects", "reaction"]):
        return "SIDE_EFFECTS"

    if any(w in msg for w in ["diet", "food", "eat", "weight"]):
        return "DIET"

    if any(w in msg for w in ["exercise", "workout", "walk", "gym"]):
        return "EXERCISE"

    if any(w in msg for w in ["what medicines", "medicines in", "prescription"]):
        return "PRESCRIPTION"

    return "GENERAL"


def chat_response(message, lang="en"):
    if not message:
        return "Please ask a health-related question."

    lang = detect_language(message)
    intent = detect_intent(message)

    # ---------------- RESPONSES ----------------

    if intent == "GREETING":
        return {
            "en": "Hello 👋 I’m SmartRx. How can I help you with your health today?",
            "ta": "வணக்கம் 👋 உங்கள் ஆரோக்கியத்திற்கு நான் எப்படி உதவலாம்?",
            "hi": "नमस्ते 👋 मैं आपकी स्वास्थ्य संबंधी सहायता कैसे कर सकता हूँ?",
        }[lang]

    if intent == "MEDICINE_INFO":
        return {
            "en": (
                "Medicines are prescribed to treat specific health conditions. "
                "Their purpose depends on diagnosis, dosage, and duration."
            ),
            "ta": (
                "மருந்துகள் குறிப்பிட்ட நோய்களுக்கு சிகிச்சையாக வழங்கப்படுகின்றன. "
                "அவை நோய், அளவு மற்றும் கால அளவைப் பொறுத்தது."
            ),
            "hi": (
                "दवाइयाँ विशेष बीमारियों के इलाज के लिए दी जाती हैं। "
                "उनका उपयोग रोग और खुराक पर निर्भर करता है।"
            ),
        }[lang]

    if intent == "SIDE_EFFECTS":
        return {
            "en": (
                "Side effects vary by medicine. Common effects may include "
                "nausea, headache, dizziness, or fatigue."
            ),
            "ta": (
                "மருந்துகளின் பக்க விளைவுகள் மாறுபடும். "
                "மயக்கம், தலைவலி, சோர்வு போன்றவை பொதுவானவை."
            ),
            "hi": (
                "दवाओं के दुष्प्रभाव अलग-अलग हो सकते हैं। "
                "मतली, सिरदर्द या थकान सामान्य हैं।"
            ),
        }[lang]

    if intent == "DIET":
        return {
            "en": (
                "A healthy diet includes vegetables, fruits, whole grains, "
                "lean protein, and limited sugar. Drink enough water daily."
            ),
            "ta": (
                "ஒரு ஆரோக்கியமான உணவில் காய்கறிகள், பழங்கள், "
                "முழுத் தானியங்கள் மற்றும் குறைந்த சர்க்கரை அடங்கும்."
            ),
            "hi": (
                "स्वस्थ आहार में सब्जियाँ, फल, साबुत अनाज, "
                "कम वसा वाला प्रोटीन शामिल होना चाहिए।"
            ),
        }[lang]

    if intent == "EXERCISE":
        return {
            "en": (
                "Regular physical activity like walking, light cardio, "
                "and stretching improves overall health."
            ),
            "ta": (
                "நடப்பு, லேசான உடற்பயிற்சி மற்றும் நீட்டிப்பு "
                "உடல்நலத்திற்கு உதவுகின்றன."
            ),
            "hi": (
                "नियमित व्यायाम जैसे चलना और हल्का कार्डियो "
                "स्वास्थ्य में सुधार करता है।"
            ),
        }[lang]

    if intent == "PRESCRIPTION":
        return {
            "en": (
                "Your prescription contains medicines selected based on "
                "your health condition and treatment needs."
            ),
            "ta": (
                "உங்கள் நோய்நிலையை அடிப்படையாகக் கொண்டு "
                "மருந்துகள் வழங்கப்பட்டுள்ளன."
            ),
            "hi": (
                "आपके प्रिस्क्रिप्शन में आपकी स्थिति के अनुसार "
                "दवाइयाँ दी गई हैं।"
            ),
        }[lang]

    # ---------------- DEFAULT ----------------
    return {
        "en": (
            "I can help you understand medicines, diet, exercise, "
            "and general health topics. Please ask your question."
        ),
        "ta": (
            "மருந்துகள், உணவு, உடற்பயிற்சி மற்றும் "
            "பொது ஆரோக்கியம் பற்றி நான் உதவ முடியும்."
        ),
        "hi": (
            "मैं दवाइयों, आहार, व्यायाम और "
            "सामान्य स्वास्थ्य विषयों में मदद कर सकता हूँ।"
        ),
    }[lang]
