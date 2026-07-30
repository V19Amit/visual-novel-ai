import streamlit as st
from google import genai
from dotenv import load_dotenv

import os
import json
import requests

from urllib.parse import quote
from gtts import gTTS

load_dotenv()

st.set_page_config(page_title="AI Visual Novel", page_icon="📖")

@st.cache_resource
def get_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

client = get_client()

st.sidebar.title("Story Settings")

genre = st.sidebar.selectbox(
    "Story Genre",
    ["Fantasy", "Sci-Fi", "Mystery", "Adventure", "Horror"],
)

art_style = st.sidebar.selectbox(
    "Art Style",
    ["Anime", "Realistic", "Watercolor", "Pixel Art", "Cyberpunk"],
)

st.title("📖 Multi-Modal Visual Novel")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "story" not in st.session_state:
    st.session_state.story = None

if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash"
    )
SYSTEM_PROMPT = f"""
You are a Visual Novel Generator.

Genre: {genre}
Art Style: {art_style}

Return ONLY valid JSON.

The JSON MUST have exactly these keys:

{{
"story_text":"...",
"image_prompt":"...",
"options":[
"Choice 1",
"Choice 2",
"Choice 3"
]
}}

Rules:
- Do not use markdown.
- Do not use ```json.
- Do not explain anything.
- Do not add any extra keys.
- The options array must always contain exactly 3 strings.
"""
# -----------------------------
# Start Story Button
# -----------------------------
if st.button("🚀 Start Story"):

    try:
        response = st.session_state.chat.send_message(
            SYSTEM_PROMPT + "\nStart the story."
        )

        # Clean response if Gemini returns markdown
        json_text = response.text.replace("```json", "").replace("```", "").strip()

        story = json.loads(json_text)
        st.write("Gemini Response:")
        st.json(story)

        st.session_state.story = story

    except Exception as e:
        st.error("Failed to generate story.")
        st.write(e)
# -----------------------------
# Display Story
# -----------------------------
if (
    st.session_state.story is not None
    and "story_text" in st.session_state.story
):

    st.subheader("📖 Story")

    st.write(st.session_state.story["story_text"])

    try:
        tts = gTTS(
            text=st.session_state.story["story_text"],
            lang="en"
        )

        tts.save("story.mp3")

        st.audio("story.mp3")

    except Exception:
        st.warning("Audio narration could not be generated.")
    
# -----------------------------
# Display Image
# -----------------------------
   # -----------------------------
# Display Image
# -----------------------------
try:
    prompt = quote(st.session_state.story["image_prompt"])

    image_url = f"https://image.pollinations.ai/prompt/{prompt}"

    st.image(image_url, use_container_width=True)

    response = requests.get(image_url)

    st.download_button(
        "📥 Download Image",
        data=response.content,
        file_name="story_image.png",
        mime="image/png"
    )

except Exception:
    st.toast("Image server is busy, skipping visual...")
# -----------------------------
# Dynamic Choices
# -----------------------------
    # -----------------------------
# Dynamic Choices
# -----------------------------
if (
    st.session_state.story is not None
    and isinstance(st.session_state.story, dict)
    and "options" in st.session_state.story
):

    st.subheader("Choose your next move")

    for option in st.session_state.story["options"]:

        if st.button(option):

            try:

                response = st.session_state.chat.send_message(option)

                json_text = (
                    response.text
                    .replace("```json", "")
                    .replace("```", "")
                    .strip()
                )

                story = json.loads(json_text)

                st.session_state.story = story

                st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")

else:
    st.warning("Story has no options.")
