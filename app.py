import streamlit as st
import time
import json
import os
from datetime import datetime
import pytz
from utils.scraper import get_stockbit_news, get_article_content
from utils.summarizer import summarize_news
from utils.notifier import send_telegram_message

import threading

# Set page config
st.set_page_config(page_title="News Extractor & Summarizer", page_icon="📈", layout="wide")

st.title("🗞️ Stock News Audio-Recap Bot")
st.markdown("This tool monitors news sources, summarizes them using Gemini Pro, and sends the recap to Telegram.")

# Initialize session state for logs and status
if "logs" not in st.session_state:
    st.session_state.logs = []

def log(message):
    now = datetime.now().strftime("%H:%M:%S")
    new_log = f"[{now}] {message}"
    st.session_state.logs.insert(0, new_log)
    if len(st.session_state.logs) > 20:
        st.session_state.logs.pop()

# Live Timer Utility
import threading
class LiveTimer:
    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.start_time = time.time()
        self.stop_event = threading.Event()
        self.thread = None

    def _run(self):
        while not self.stop_event.is_set():
            elapsed = round(time.time() - self.start_time, 1)
            self.placeholder.markdown(f"⏱️ **Live Timer: {elapsed}s**")
            time.sleep(0.1)

    def start(self):
        self.stop_event.clear()
        self.start_time = time.time()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        if self.thread:
            self.stop_event.set()
            self.thread.join(timeout=1.0)
            self.placeholder.empty()
        return round(time.time() - self.start_time, 1)

# Helper to load/save last processed titles with metadata
DATA_FILE = "last_titles.json"

def load_processed_data():
    default_data = {
        "Stockbit": {"title": "", "time": "-"}
    }
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
            if "Stockbit" in data:
                if isinstance(data["Stockbit"], str):
                    data["Stockbit"] = {"title": data["Stockbit"], "time": "Migrated"}
            else:
                data["Stockbit"] = default_data["Stockbit"]
            
            # Clean up old Growin/MOST keys if they exist
            if "Growin" in data:
                del data["Growin"]
            if "MOST" in data:
                del data["MOST"]
                
            return data
        except Exception:
            return default_data
    return default_data

def save_processed_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

# Main Logic
def run_check(force_sb=False, bypass_seen=False):
    data = load_processed_data()
    jakarta_tz = pytz.timezone('Asia/Jakarta')
    now_jakarta = datetime.now(jakarta_tz)
    timestamp = now_jakarta.strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Check Stockbit
    if force_sb or not force_sb: # Run if specifically asked or if it's a general check
        with st.status("🔍 Checking Stockbit Snips...", expanded=True) as status:
            sb_news = get_stockbit_news()
            if sb_news:
                if bypass_seen or sb_news['title'] != data["Stockbit"]["title"]:
                    log(f"New article: {sb_news['title']}")
                    
                    status.update(label=f"🤖 Summarizing Stockbit with Gemini...", state="running")
                    timer_placeholder = st.empty()
                    timer = LiveTimer(timer_placeholder)
                    timer.start()
                    
                    content = get_article_content(sb_news['link'])
                    if content:
                        summary = summarize_news(sb_news['title'], content, source="Stockbit")
                        elapsed = timer.stop()
                        
                        if summary.startswith("ERROR"):
                            log(f"❌ Gemini Error: {summary}")
                            send_telegram_message(f"⚠️ Stockbit Summarization Failed\n{summary}")
                            status.update(label=f"❌ {summary}", state="error")
                        else:
                            status.update(label=f"✅ Stockbit summarized in {elapsed}s", state="complete")
                            if send_telegram_message(summary):
                                data["Stockbit"] = {"title": sb_news['title'], "time": timestamp}
                                save_processed_data(data)
                                log(f"✅ Summary sent to Telegram ({elapsed}s).")
                            else:
                                log("❌ Failed to send Stockbit message.")
                    else:
                        timer.stop()
                        log("⚠️ Could not extract Stockbit content.")
                        send_telegram_message(f"⚠️ Stockbit Content Extraction Failed for: {sb_news['title']}")
                        status.update(label="❌ Failed to extract content", state="error")
                else:
                    log("ℹ️ No new Stockbit articles.")
                    status.update(label="ℹ️ No new Stockbit articles found.", state="complete")
                    data["Stockbit"]["time"] = timestamp
                    save_processed_data(data)

# Background Worker
def background_worker():
    while True:
        try:
            # We skip the st.status in the background worker as it's not and-UI thread
            # To handle this, we'd need to separate the UI logic from the runner
            # For now, the worker will just run the core functions silently
            # background worker always checks everything if it's new
            run_check(force_sb=False, bypass_seen=False)
        except Exception:
            pass
        time.sleep(3600)

@st.cache_resource
def start_background_worker():
    thread = threading.Thread(target=background_worker, daemon=True)
    thread.start()
    return True

# Start background worker globally (runs once per server instance)
start_background_worker()

# UI Layout
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📊 Latest News Status")
    current_data = load_processed_data()
    table_data = [
        {"Source": "Stockbit", "Latest Title": current_data["Stockbit"]["title"], "Last Refresh": current_data["Stockbit"]["time"]}
    ]
    st.table(table_data)
    
    st.subheader("🚀 Manual Controls")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 Refresh Check", use_container_width=True):
            log("Manual Refresh initiated...")
            run_check(force_sb=False, bypass_seen=False)
            st.rerun()
    with c2:
        if st.button("📈 Force Check (Bypass Seen)", use_container_width=True):
            log("Manual Force Refresh initiated...")
            run_check(force_sb=True, bypass_seen=True)
            st.rerun()
    
    if st.button("🗑️ Clear News Status (Simulate First Run)", use_container_width=True):
            if os.path.exists(DATA_FILE):
                os.remove(DATA_FILE)
            st.session_state.logs = []
            log("🗑️ History cleared. Ready for fresh run.")
            st.rerun()

with col2:
    st.subheader("📜 Logs")
    for l in st.session_state.logs:
        st.write(l)

st.divider()
st.info("The bot runs automatically every hour in the background. Manual refresh will bypass all filters and send summaries immediately.")



