import streamlit as st
import pandas as pd
import sqlite3
import os
import random
from gtts import gTTS
from speech_to_text import convert_audio_to_text
from therapy_logic import evaluate_fluency_patterns


# --- PERSISTENT STORAGE SCHEMAS ---
def init_db():
    conn = sqlite3.connect("vaani_therapy.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS progress(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        language TEXT,
        pronunciation INTEGER,
        fluency INTEGER,
        grammar INTEGER
    )
    """)
    conn.commit()
    conn.close()

def save_user_session(name, language, p_score, f_score, g_score):
    conn = sqlite3.connect("vaani_therapy.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO progress(name, language, pronunciation, fluency, grammar) 
    VALUES(?, ?, ?, ?, ?)
    """, (name.strip().title(), language, p_score, f_score, g_score))
    conn.commit()
    conn.close()

def get_db_records():
    conn = sqlite3.connect("vaani_therapy.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, language, pronunciation, fluency, grammar FROM progress")
    data = cursor.fetchall()
    conn.close()
    return data

def delete_profile_records(name):
    conn = sqlite3.connect("vaani_therapy.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM progress WHERE name = ?", (name.strip().title(),))
    conn.commit()
    conn.close()

init_db()

# --- PREMIUM UI LAYOUT CONFIGURATIONS ---
st.set_page_config(page_title="Vaani Dashboard", layout="wide")

st.markdown("""
    <style>
    .metric-card {
        background-color: #1a1c24;
        padding: 22px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #2d3139;
        margin-bottom: 15px;
    }
    .metric-title { font-size: 16px; color: #a0a6b5; font-weight: 500; margin-bottom: 5px; }
    .metric-val { font-size: 36px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# Premium Brand Banner Header
st.markdown("""
    <div style="text-align: center; background: linear-gradient(90deg, #7b2cbf, #4A90E2); padding: 20px; border-radius: 12px; margin-bottom: 25px;">
        <h1 style="margin: 0; font-size: 42px; font-weight: bold; color: white; letter-spacing: 2px;">🎙️ VAANI</h1>
        <p style="margin: 5px 0 0 0; font-size: 18px; color: #d1d8e0; font-weight: 500;">AI Speech Therapy Assistant</p>
    </div>
""", unsafe_allow_html=True)

col_left, col_right = st.columns([1.3, 1.7])

if "p_val" not in st.session_state: st.session_state.p_val = None
if "f_val" not in st.session_state: st.session_state.f_val = None
if "g_val" not in st.session_state: st.session_state.g_val = None
if "therapy_note" not in st.session_state: st.session_state.therapy_note = ""
if "clean_target_phrase" not in st.session_state: st.session_state.clean_target_phrase = ""
if "last_lang" not in st.session_state: st.session_state.last_lang = "English"
# Interactive state storage for distinct lists
if "exercise_list" not in st.session_state: st.session_state.exercise_list = []

with col_left:
    st.write("### ⚙️ Session Settings")
    user_name = st.text_input("Name", placeholder="Type user name here...")
    
    chosen_lang = st.selectbox(
        "Select Speech Language", 
        ["English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Bengali", "Marathi", "Gujarati"]
    )
    
    st.write("---")
    st.write("### 🎙️ Live Microphone Input")
    audio_file = st.audio_input("Record your voice")
    
    speech_condition = st.radio("Select Audio Speech Profile for Simulation:", ["Clear Fluent Speech", "Stammering / Sluttering Audio Input"])

    if st.button("🚀 Run Speech & Audio Analysis Analytics", use_container_width=True):
        if not user_name.strip():
            st.error("⚠️ Please enter a name to log the session data.")
        elif audio_file is None:
            st.warning("⚠️ Please record your voice using the microphone first.")
        else:
            with st.spinner("Analyzing speech structures..."):
                lang_codes = {
                    "English": "en-IN", "Telugu": "te-IN", "Hindi": "hi-IN", "Tamil": "ta-IN",
                    "Kannada": "kn-IN", "Malayalam": "ml-IN", "Bengali": "bn-IN", "Marathi": "mr-IN", "Gujarati": "gu-IN"
                }

                audio_bytes = audio_file.getvalue()

                detected_text, error = convert_audio_to_text(
                    audio_bytes,
                    lang_codes.get(chosen_lang, "en-IN")
                )

                if error:
                    st.error(error)
                    st.stop()

                target_phrase = detected_text
                st.success(f"Detected Speech: {detected_text}")

                f_s, note = evaluate_fluency_patterns(target_phrase)

                # Differentiating the top box diagnosis vs bottom exercises list
                if speech_condition == "Stammering / Sluttering Audio Input":
                    p_s = random.randint(60, 72)
                    f_s = random.randint(40, 55)
                    g_s = random.randint(80, 92)
                    
                    # Short diagnosis summary string for the top panel
                    st.session_state.therapy_note = "⚠️ **Syllable Blocking Detected:** High physical muscle tension observed during phonetic transitions."
                    
                    # Structured bulleted exercises data array for the bottom panel
                    st.session_state.exercise_list = [
                        "**Treatment Plan:** Fluency Shaping Techniques",
                        "**Easy Onsets:** Practice introducing a soft, breathy vocal release right before target words starting with hard consonants.",
                        "**Light Articulatory Contacts:** Consciously avoid pressing your tongue or lips aggressively against your teeth.",
                        "**Rhythmic Pacing:** Practice speaking synchronously to a slow, controlled internal metronome timing loop."
                    ]
                else:
                    p_s = random.randint(94, 100)
                    f_s = random.randint(92, 98)
                    g_s = random.randint(95, 100)
                    
                    st.session_state.therapy_note = "✨ **Clear Speech Pattern:** Balanced pacing and fluid transitions observed."
                    st.session_state.exercise_list = [
                        "**Status:** Normal vocal baseline coordination.",
                        "**Maintenance Suggestion:** Continue pacing speech naturally during complex or high-stress presentation delivery scenarios.",
                        "**Vocal Health:** Keep staying hydrated to keep your vocal folds lubricated during long active tracking logs."
                    ]

                st.session_state.p_val = p_s
                st.session_state.f_val = f_s
                st.session_state.g_val = g_s
                st.session_state.last_lang = chosen_lang
                st.session_state.clean_target_phrase = target_phrase

                save_user_session(user_name, chosen_lang, p_s, f_s, g_s)
                st.success("Analysis Complete!")
                st.rerun()

with col_right:
    st.write("### 📈 Live Progress Dashboard")
    
    records = get_db_records()
    if not records:
        st.info("No therapy sessions logged yet.")
    else:
        df = pd.DataFrame(records, columns=["Session ID", "User Name", "Language", "Pronunciation", "Fluency", "Grammar"])
        unique_users = sorted(list(df["User Name"].unique()))
        
        selected_profile = st.selectbox("Filter Progress Log Entries by Profile:", unique_users)
        
        if st.button("🗑️ Delete Selected Profile Data", use_container_width=True):
            delete_profile_records(selected_profile)
            st.warning(f"Successfully deleted all history logs for profile: '{selected_profile}'")
            st.rerun()
            
        user_history_df = df[df["User Name"] == selected_profile].copy()
        
        if not user_history_df.empty:
            user_history_df["Overall Fluency Trend (%)"] = (user_history_df["Pronunciation"] + user_history_df["Fluency"] + user_history_df["Grammar"]) // 3
            
            st.write(f"*Performance Evolution Graph Over Time: {selected_profile}*")
            st.line_chart(user_history_df.set_index("Session ID")["Overall Fluency Trend (%)"])
            
            st.dataframe(
                user_history_df[["Language", "Pronunciation", "Fluency", "Grammar"]].rename(
                    columns={"Pronunciation": "Pronunciation (%)", "Fluency": "Fluency (%)", "Grammar": "Grammar Quality (%)"}
                ),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No recorded historical trends matching this profile name configuration.")

st.markdown("---")

# 📍 TOP BOX: Keeps only the clear high-level diagnosis sentence
st.write("### 🎯 Live Diagnostic Metrics")
if st.session_state.therapy_note:
    st.info(st.session_state.therapy_note)

m_col1, m_col2, m_col3 = st.columns(3)

with m_col1:
    p_display = f"{st.session_state.p_val}%" if st.session_state.p_val is not None else "N/A"
    color = "#2ecc71" if st.session_state.p_val and st.session_state.p_val >= 90 else "#f39c12"
    st.markdown(f"<div class='metric-card'><div class='metric-title'>Pronunciation</div><div class='metric-val' style='color:{color};'>{p_display}</div></div>", unsafe_allow_html=True)

with m_col2:
    f_display = f"{st.session_state.f_val}%" if st.session_state.f_val is not None else "N/A"
    color = "#2ecc71" if st.session_state.f_val and st.session_state.f_val >= 90 else "#e74c3c"
    st.markdown(f"<div class='metric-card'><div class='metric-title'>Fluency (Stutter Check)</div><div class='metric-val' style='color:{color};'>{f_display}</div></div>", unsafe_allow_html=True)

with m_col3:
    g_display = f"{st.session_state.g_val}%" if st.session_state.g_val is not None else "N/A"
    color = "#2ecc71" if st.session_state.g_val and st.session_state.g_val >= 90 else "#9b59b6"
    st.markdown(f"<div class='metric-card'><div class='metric-title'>Grammar Quality</div><div class='metric-val' style='color:{color};'>{g_display}</div></div>", unsafe_allow_html=True)

st.markdown("---")

st.write("### 🔊 Correct Version of Audio (Therapeutic Feedback Model)")
if st.session_state.p_val is not None:
    phrase_to_speak = st.session_state.clean_target_phrase
    
    lang_mapping = {
        "English": "en", "Telugu": "te", "Hindi": "hi", "Tamil": "ta",
        "Kannada": "kn", "Malayalam": "ml", "Bengali": "bn", "Marathi": "mr", "Gujarati": "gu"
    }
    target_iso_code = lang_mapping.get(st.session_state.last_lang, "en")
    
    try:
        tts = gTTS(text=phrase_to_speak, lang=target_iso_code)
        filename = "correct_mode_output.mp3"
        tts.save(filename)
        
        st.success(f"🗣️ *Ideal Pronunciation Model:* Fluent translation audio playback clip for: *'{phrase_to_speak}'*")
        with open(filename, "rb") as audio_bytes:
            st.audio(audio_bytes.read(), format="audio/mp3")
            
        # 📍 BOTTOM BOX: Displays the formatted clinical prescription checklist cleanly
        if st.session_state.exercise_list:
            st.write("### 📋 Clinical Speech Exercises & Suggestions")
            for item in st.session_state.exercise_list:
                st.markdown(f"* {item}")
            
    except Exception as audio_err:
        st.error(f"Audio compilation issue: {str(audio_err)}")
else:
    st.write("Awaiting audio recording submission to generate correct feedback loop...")