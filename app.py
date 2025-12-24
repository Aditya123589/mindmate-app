import streamlit as st
from openai import OpenAI
from textblob import TextBlob

# --- CONFIGURATION ---
# Replace 'YOUR_API_KEY_HERE' with your actual OpenAI API key if running locally.
# ideally, use Streamlit secrets for security, but for this tutorial, we will input it in the app sidebar.
st.set_page_config(page_title="MindMate", page_icon="🧠")

# --- SIDEBAR & SETUP ---
st.sidebar.title("🧠 MindMate Settings")
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")

if not api_key:
    st.warning("Please enter your OpenAI API key in the sidebar to start.")
    st.stop()

client = OpenAI(api_key=api_key)

# Initialize chat history in session state if it doesn't exist
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a supportive, empathetic mental health companion for students. You are NOT a psychologist. Validate feelings first, then offer a relaxation tip. Keep responses concise and warm."}
    ]

# --- SAFETY FUNCTIONS ---
def check_safety(text):
    crisis_keywords = ['suicide', 'kill myself', 'die', 'hurt myself', 'end it', 'cutting']
    for word in crisis_keywords:
        if word in text.lower():
            return True
    return False

# --- UI LAYOUT ---
st.title("🧠 MindMate: Student Support Bot")
st.markdown("I'm here to listen. This is a **safe space**. (Note: I am an AI, not a human doctor.)")

# Display previous chat messages
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# --- MAIN CHAT LOGIC ---
if user_input := st.chat_input("How are you feeling right now?"):
    
    # 1. Show user message
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 2. Safety Check
    if check_safety(user_input):
        safety_msg = "⚠️ **It sounds like you are in serious pain. Please reach out to a professional immediately.** \n\n🔴 **Suicide & Crisis Lifeline:** Call 988 (US) or 112 (EU). \n🔴 **Campus Health:** Visit your student center."
        with st.chat_message("assistant"):
            st.error(safety_msg)
        st.session_state.messages.append({"role": "assistant", "content": safety_msg})
    
    else:
        # 3. Sentiment Analysis (Optional visual indicator)
        blob = TextBlob(user_input)
        sentiment_score = blob.sentiment.polarity
        
        # Simple logic to add context for the AI
        mood_context = ""
        if sentiment_score < -0.3:
            mood_context = "(Context: User seems stressed/negative. Be extra comforting.)"
        elif sentiment_score > 0.3:
            mood_context = "(Context: User seems happy. Celebrate with them!)"

        # 4. Generate AI Response
        try:
            full_prompt = st.session_state.messages + [{"role": "system", "content": mood_context}]
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=full_prompt
            )
            bot_reply = response.choices[0].message.content
            
            with st.chat_message("assistant"):
                st.markdown(bot_reply)
            
            st.session_state.messages.append({"role": "assistant", "content": bot_reply})
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
