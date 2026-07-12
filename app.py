import streamlit as st
import json
import os

# --- PAGE CONFIG & SESSION STATE ---
st.set_page_config(page_title="Chinese Spelling Test", page_icon="📝")

# Initialize persistent file for data storage
DATA_FILE = "spelling_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

db = load_data()

# Initialize session states for test tracking
if "current_index" not in st.session_state:
    st.session_state.current_index = 0
if "test_active" not in st.session_state:
    st.session_state.test_active = False

# --- AUDIO SPEECH FUNCTION (Browser Native Chinese TTS) ---
def speak_chinese(text):
    """Injects JavaScript to trigger native browser speech synthesis in Chinese."""
    js_code = f"""
    <script>
        var msg = new SpeechSynthesisUtterance("{text}");
        msg.lang = "zh-CN";
        window.speechSynthesis.speak(msg);
    </script>
    """
    st.components.v1.html(js_code, height=0, width=0)

# --- UI HEADER ---
st.title("📝 Chinese Spelling Practice")
st.write("Save your list for the week and practice spelling out loud!")

# --- USER MANAGEMENT ---
st.sidebar.header("👤 Profile & Weekly List")
user_name = st.sidebar.text_input("Enter User Name:", value="Student 1").strip()

if user_name:
    if user_name not in db:
        db[user_name] = []
        save_data(db)
    
    user_list = db[user_name]
    
    # Action to clear/reset the weekly list
    if st.sidebar.button("🗑️ Delete & Start Fresh Weekly List"):
        db[user_name] = []
        save_data(db)
        st.session_state.test_active = False
        st.session_state.current_index = 0
        st.sidebar.success("Previous list cleared! Add your fresh entries below.")
        st.rerun()

    # --- LIST INPUT SECTION ---
    if not st.session_state.test_active:
        st.subheader(f"✏️ Manage List for: {user_name}")
        
        # Display current entries
        if user_list:
            st.write("**Your Current Word/Sentence List:**")
            for i, item in enumerate(user_list, 1):
                st.write(f"{i}. {item}")
        else:
            st.info("Your list is currently empty. Add items below to start.")

        # Input box to add words/sentences
        new_items = st.text_area("Enter Chinese words or sentences (One per line):")
        if st.button("💾 Save List"):
            if new_items.strip():
                # Split by new lines, remove whitespace, filter out empty lines
                parsed_items = [line.strip() for line in new_items.split("\n") if line.strip()]
                db[user_name] = parsed_items
                save_data(db)
                st.success(f"Successfully saved {len(parsed_items)} items under '{user_name}'!")
                st.rerun()

        # Start button
        if user_list:
            st.write("---")
            if st.button("🚀 Start Spelling Test", type="primary"):
                st.session_state.test_active = True
                st.session_state.current_index = 0
                st.rerun()

    # --- TEST RUNNING SECTION ---
    else:
        st.subheader(f"🎧 Test Mode Active")
        
        total_items = len(user_list)
        idx = st.session_state.current_index
        
        if idx < total_items:
            current_word = user_list[idx]
            
            # Progress tracking
            st.progress((idx + 1) / total_items)
            st.write(f"**Item {idx + 1} of {total_items}**")
            
            # Trigger audio automatically on step load
            # Note: Browsers require user interaction first, so clicking "Start" or "Next" allows this to play.
            speak_chinese(current_word)
            
            st.info("🤖 *Listening window active. Writing down your answer?*")
            
            # Controls
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Repeat Word/Sentence", use_container_width=True):
                    speak_chinese(current_word)
                    
            with col2:
                if st.button("➡️ Done / Next Question", use_container_width=True, type="primary"):
                    st.session_state.current_index += 1
                    st.rerun()
                    
            st.write("---")
            if st.button("🛑 Quit Test"):
                st.session_state.test_active = False
                st.session_state.current_index = 0
                st.rerun()
                
        else:
            # Test finished screen
            st.balloons()
            st.success("🎉 Outstanding! You've reached the end of your spelling list!")
            if st.button("↩️ Return to Main Menu"):
                st.session_state.test_active = False
                st.session_state.current_index = 0
                st.rerun()
else:
    st.warning("Please enter a username in the sidebar to begin.")
