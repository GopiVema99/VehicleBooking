import streamlit as st
import os
from pathlib import Path
from dotenv import load_dotenv
from backend.vehicle_loader import load_vehicles, get_available_vehicles
from backend.booking_manager import get_all_bookings
from backend.ai_agent import chat, build_vehicle_context, build_booking_context
import pandas as pd

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

st.set_page_config(
    page_title="AutoService AI — Your Smart Booking Assistant",
    page_icon="🚗",
    layout="wide",
)

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #0f1b2d;
        color: #e0e6f0;
    }

    section[data-testid="stSidebar"] {
        background-color: #152236;
        border-right: 1px solid #1e3a5f;
    }

    section[data-testid="stSidebar"] * {
        color: #c8d8e8 !important;
    }

    .main-title {
        font-size: 2rem;
        font-weight: 700;
        color: #00b4d8;
        margin-bottom: 0.25rem;
    }

    .main-subtitle {
        font-size: 0.95rem;
        color: #7a9ab8;
        margin-bottom: 1.5rem;
    }

    .sidebar-section {
        background: #1a2e45;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 14px;
        border: 1px solid #1e3a5f;
    }

    .sidebar-section h4 {
        color: #00b4d8 !important;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 8px;
    }

    .stat-box {
        background: #0f2a40;
        border-radius: 8px;
        padding: 8px 12px;
        display: inline-block;
        color: #00b4d8 !important;
        font-size: 1.4rem;
        font-weight: 700;
        margin-right: 6px;
    }

    .stat-label {
        color: #7a9ab8 !important;
        font-size: 0.78rem;
    }

    div[data-testid="stChatMessage"] {
        border-radius: 14px;
        padding: 4px 0;
    }

    .stChatMessage[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background-color: #1a2e45;
    }

    .stChatMessage[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background-color: #152236;
    }

    div[data-testid="stChatInput"] textarea {
        background-color: #1a2e45 !important;
        color: #e0e6f0 !important;
        border: 1px solid #1e3a5f !important;
        border-radius: 10px !important;
    }

    .stButton > button {
        background-color: #1a2e45;
        color: #00b4d8 !important;
        border: 1px solid #00b4d8;
        border-radius: 8px;
        font-size: 0.82rem;
        width: 100%;
        margin-bottom: 4px;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background-color: #00b4d8;
        color: #0f1b2d !important;
    }

    .success-box {
        background: linear-gradient(135deg, #0d3d2e, #0f4f3a);
        border: 1px solid #00c48c;
        border-radius: 10px;
        padding: 12px 16px;
        color: #a0f0d0;
        font-size: 0.9rem;
        margin: 8px 0;
    }

    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }

    .stSpinner > div {
        color: #00b4d8 !important;
    }

    h1, h2, h3, h4, h5 {
        color: #c8d8e8;
    }

    .stMarkdown p {
        color: #c8d8e8;
    }
</style>
""", unsafe_allow_html=True)


# --- Session State Init ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vehicles" not in st.session_state:
    st.session_state.vehicles = load_vehicles("data/vehicles.xlsx")
if "initialized" not in st.session_state:
    st.session_state.initialized = False
if "pending_input" not in st.session_state:
    st.session_state.pending_input = None


def get_bookings():
    return get_all_bookings()


# --- Sidebar ---
with st.sidebar:
    st.markdown("## 🚗 AutoService AI")
    st.markdown("<span style='color:#7a9ab8;font-size:0.82rem;'>Smart Vehicle Booking Assistant</span>", unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="sidebar-section"><h4>⚡ Quick Actions</h4>', unsafe_allow_html=True)
    if st.button("📅 Book a Service"):
        st.session_state.pending_input = "I'd like to book a vehicle service."
    if st.button("🔍 Enquire on a Booking"):
        st.session_state.pending_input = "I'd like to enquire about my booking."
    if st.button("❌ Cancel a Booking"):
        st.session_state.pending_input = "I need to cancel my booking."
    if st.button("🔄 Reschedule a Booking"):
        st.session_state.pending_input = "I'd like to reschedule my booking."
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section"><h4>🚙 Vehicle Data</h4>', unsafe_allow_html=True)
    available = [v for v in st.session_state.vehicles if str(v.get("availability", "")) == "Available"]
    total = len(st.session_state.vehicles)
    st.markdown(f'<span class="stat-box">{len(available)}</span><span class="stat-label"> available / {total} total</span>', unsafe_allow_html=True)

    if st.session_state.vehicles:
        preview_df = pd.DataFrame(st.session_state.vehicles[:5])[["vehicle_id", "make", "model", "year", "availability"]]
        st.dataframe(preview_df, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section"><h4>📋 Active Bookings</h4>', unsafe_allow_html=True)
    bookings = get_bookings()
    confirmed = [b for b in bookings if b.get("status") == "Confirmed"]
    st.markdown(f'<span class="stat-box">{len(confirmed)}</span><span class="stat-label"> confirmed booking(s)</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.divider()
    if st.button("🔄 Refresh Vehicle Data"):
        st.session_state.vehicles = load_vehicles("data/vehicles.xlsx")
        st.success("Vehicle data refreshed!")
        st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.initialized = False
        st.rerun()


# --- Main Chat Area ---
st.markdown('<div class="main-title">🚗 AutoService AI</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">Your Smart Vehicle Service Booking Assistant</div>', unsafe_allow_html=True)

WELCOME_MESSAGE = (
    "👋 Welcome to AutoService AI! I'm **ServiceBot**, your personal vehicle service assistant. "
    "I can help you **book**, **enquire**, **cancel**, or **reschedule** a service. How can I help you today?"
)

if not st.session_state.initialized:
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(WELCOME_MESSAGE)
    st.session_state.initialized = True

for msg in st.session_state.messages:
    role = msg["role"]
    avatar = "🤖" if role == "assistant" else "👤"
    with st.chat_message(role, avatar=avatar):
        st.markdown(msg["content"])

# Handle quick-action button pre-fills
if st.session_state.pending_input:
    user_input = st.session_state.pending_input
    st.session_state.pending_input = None

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("ServiceBot is thinking..."):
            vehicle_ctx = build_vehicle_context(st.session_state.vehicles)
            booking_ctx = build_booking_context(get_bookings())
            reply = chat(st.session_state.messages, vehicle_ctx, booking_ctx)
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

# Chat input
if user_input := st.chat_input("Type your message here..."):
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("ServiceBot is thinking..."):
            vehicle_ctx = build_vehicle_context(st.session_state.vehicles)
            booking_ctx = build_booking_context(get_bookings())
            reply = chat(st.session_state.messages, vehicle_ctx, booking_ctx)
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
