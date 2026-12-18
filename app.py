import streamlit as st
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from gtts import gTTS
import re

st.set_page_config(
    page_title="Sarala Vaani",
    page_icon="🎙️",
    layout="wide"
)
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

def extract_sections(text):
    headings = [
        "SIMPLE EXPLANATION",
        "IMPORTANT DATES AND DEADLINES",
        "IMPORTANT DETAILS",
        "THREE ACTIONS TO TAKE"
    ]

    sections = {}
    current_heading = None

    for line in text.splitlines():
        cleaned = line.strip().lstrip("#").strip()

        matched = None
        for heading in headings:
            if heading in cleaned.upper():
                matched = heading
                break

        if matched:
            current_heading = matched
            sections[current_heading] = ""
        elif current_heading:
            sections[current_heading] += line + "\n"

    return sections

# Load custom design
with open("styles.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Hero section
st.markdown("""
<div class="hero">
    <h1>🎙️ Sarala Vaani</h1>
    <h2>Your Documents. Your Language. Your Voice.</h2>
    <p>
        Understand complicated government notices, bank letters
        and official documents through the power of AI.
        Listen, learn and take action in your own language.
    </p>
</div>
""", unsafe_allow_html=True)

# Features
st.markdown(
    '<p class="section-title">✨ Your AI Language Companion</p>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

features = [
    ("📄", "Document Understanding",
     "Turn complicated documents into simple explanations."),
    ("🌐", "Your Language",
      "Understand information in six Indian languages."),
    ("🔊", "Voice Assistance",
     "Listen to explanations in your preferred language.")
]

for col, (icon, title, description) in zip(
    [col1, col2, col3], features
):
    with col:
        st.markdown(f"""
        <div class="feature-card">
            <h2>{icon}</h2>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# Upload section
st.markdown(
    "<p class='section-title'>📝 Let's Understand Your Document</p>",
    unsafe_allow_html=True
)

language = st.selectbox(
    "Choose your preferred language",
    ["English","Telugu", "Hindi", "Tamil","Kannada","Malayalam"]
)

uploaded_file = st.file_uploader(
    "Upload your document image",
    type=["jpg", "jpeg", "png"]
)


if uploaded_file:
    st.markdown("### 📋 Document Preview")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.image(
            uploaded_file,
            caption="Your uploaded document",
            use_container_width=True
        )

    with col2:
        st.success("Document uploaded successfully!")
        st.markdown("**📄 File Name:**")
        st.write(uploaded_file.name)

        st.markdown("**🌐 Selected Language:**")
        st.write(language)

        st.markdown("**📦 File Size:**")
        st.write(f"{uploaded_file.size / 1024:.2f} KB")

    st.markdown("---")
    st.markdown("### 🧠 Understand Your Document")

    if st.button("✨ Explain My Document", use_container_width=True):
        with st.spinner("Sarala Vaani is reading your document... 💜"):
            try:
                image_bytes = uploaded_file.getvalue()

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=uploaded_file.type
                        ),
                        f"""
                        Read the uploaded document carefully.

                        Explain everything ONLY in {language}.
                        Use simple, natural, everyday {language}.
                        Do not switch to another language.

                        Use these exact four headings in English:

                        1. SIMPLE EXPLANATION
                        Explain what the document is about.

                        2. IMPORTANT DATES AND DEADLINES
                        Mention all dates and deadlines. If none are mentioned, say so.

                        3. IMPORTANT DETAILS
                        Explain eligibility, benefits, requirements, documents needed
                        and instructions, if available.

                        4. THREE ACTIONS TO TAKE
                        Give exactly three practical actions.

                        IMPORTANT RULES:
                        - Use only information from the uploaded document.
                        - Never invent dates, eligibility rules or benefits.
                        - Clearly mention missing or unclear information.
                        - Use bullet points where helpful.
                        - Keep the explanation easy to understand.
                        - Preserve all numbers, amounts, dates and percentages exactly as written in the document.
                        - Never change the position of digits or assume missing digits.
                        - If a number is unclear, explicitly say it is unclear.
                        - Do not add benefits or eligibility conditions that are not stated in the document.
                        """
                    ]
                )

                st.markdown("""
                <div class="result-banner">
                    <h2>🎉 Your Document Is Ready!</h2>
                    <p>Sarala Vaani has simplified your document.
                    Read the explanation below and listen in your preferred language.</p>
                </div>
                """, unsafe_allow_html=True)
                st.info(
                    "💡 This explanation is AI-generated. "
                    "Verify important dates, eligibility and instructions "
                    "with the original document or relevant official department."
                )
                sections = extract_sections(response.text)

                cards = [
                    ("📖", "SIMPLE EXPLANATION", "simple-card"),
                    ("📅", "IMPORTANT DATES AND DEADLINES", "date-card"),
                    ("📌", "IMPORTANT DETAILS", "details-card"),
                    ("✅", "THREE ACTIONS TO TAKE", "actions-card")
                ]

                for icon, heading, css_class in cards:
                    content = sections.get(heading, "")

                    if content.strip():
                        content = content.replace(r"\*\*", "**")
                        content = content.replace(r"\*", "*")
                        content = content.replace(r"\_", "_")

                        with st.container(key=css_class):
                            st.markdown(f"### {icon} {heading}")
                            st.markdown(content)
                st.markdown("""
                <div class="audio-banner">
                    <h3>🎙️ Listen to Your Explanation</h3>
                    <p>Hear your explanation in your selected language.</p>
                </div>
                """, unsafe_allow_html=True)
                try:
                    language_codes = {
                        "English": "en",
                        "Telugu": "te",
                        "Hindi": "hi",
                        "Tamil": "ta",
                        "Kannada": "kn",
                        "Malayalam": "ml"
                    }

                    audio_text = response.text

                    # Remove Markdown headings
                    audio_text = re.sub(r'#+\s*', '', audio_text)

                    # Remove bold and italic markers
                    audio_text = re.sub(r'\*+', '', audio_text)
                    audio_text = re.sub(r'_+', '', audio_text)

                    # Remove horizontal lines
                    audio_text = re.sub(r'-{3,}', '', audio_text)

                    # Remove bullet symbols
                    audio_text = re.sub(r'^\s*[-•]\s*', '', audio_text, flags=re.MULTILINE)

                    # Remove extra blank lines
                    audio_text = re.sub(r'\n+', '. ', audio_text)

                    # Limit audio text
                    audio_text = audio_text[:4000]

                    tts = gTTS(
                        text=audio_text,
                        lang=language_codes[language],
                        slow=False,
                        timeout=30
                    )

                    audio_file = "sarala_vaani_audio.mp3"
                    tts.save(audio_file)

                    st.audio(audio_file, format="audio/mp3")

                    with open(audio_file, "rb") as audio:
                        st.download_button(
                            "⬇️ Download Audio",
                            data=audio,
                            file_name="Sarala_Vaani_Explanation.mp3",
                            mime="audio/mp3"
                        )

                except Exception as e:
                    st.error(f"Voice generation failed: {e}")

            except Exception as e:
                st.error(f"Unable to explain document: {e}")

st.caption("💜 Sarala Vaani | Making information accessible to everyone.")


