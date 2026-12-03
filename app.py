"""
app.py
NutriBot — AI Food & Nutrition Intelligence Application
Designed to match the exact mint, teal, and slate UI screenshot:
- Food logo 🥗 in front of header and sidebar
- Aligned sidebar items (bubble alignment radio cards + try asking pills)
- Minimized, centered searchbar (max-width: 580px)
- Perfectly aligned centered footer disclaimer
- Clean, bug-free chat bubbles with no raw HTML leaks
- Dark color text for ALL elements (high contrast, ultra-readable)
"""

import os
import re
from html import escape
from datetime import datetime
import pandas as pd
import streamlit as st
import altair as alt

# ----------------- Gemini API Integration ----------------- #
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError, RateLimitError, APIConnectionError, APIStatusError

load_dotenv(Path(__file__).resolve().parent / ".env")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

def _api_key_configured() -> bool:
    """Check configuration without making a billable API request."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return bool(key and key not in {"YOUR_API_KEY_HERE", "your_actual_api_key", "YOUR_GEMINI_API_KEY_HERE"})

def ask_gemini(user_question: str, food_context: str = "", chat_history: list = None) -> str:
    """
    Send a question to the Gemini API.
    - Handles nutrition queries AND general conversation.
    - Optionally injects dataset food context and full chat history.
    """
    system_prompt = (
        "You are NutriBot, a friendly and knowledgeable AI assistant specialized in food "
        "and nutrition. You can answer:\n"
        "  • Nutrition questions: calories, macros, vitamins, minerals, diet plans\n"
        "  • Food comparisons and recommendations\n"
        "  • General health and wellness questions\n"
        "  • General conversation and questions about your capabilities\n\n"
        "When answering nutrition questions, be accurate and cite numbers when you know them. "
        "For general questions, be warm, helpful, and concise. "
        "Use markdown (bold, tables, bullet lists) to format your answers clearly. "
        "Distinguish dataset facts from estimates; do not invent nutrient values."
    )
    if food_context:
        system_prompt += f"\n\nRelevant food data from the NutriBot dataset:\n{food_context}"

    # Build messages list with history for context-awareness
    messages = [{"role": "system", "content": system_prompt}]
    if chat_history:
        for msg in chat_history[-8:]:  # last 8 messages for context window efficiency
            role = "assistant" if msg["role"] == "assistant" else "user"
            messages.append({"role": role, "content": msg["content"]})
    # Ensure the current question is the final user message
    if not messages or messages[-1]["content"] != user_question:
        messages.append({"role": "user", "content": user_question})

    if not _api_key_configured():
        return "⚠️ Add your Gemini API key to the .env file and restart Streamlit."
    try:
        client = OpenAI(
            api_key=os.environ["GEMINI_API_KEY"].strip(),
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            timeout=45.0,
            max_retries=1,
        )
        response = client.chat.completions.create(
            model=GEMINI_MODEL, messages=messages, max_tokens=4096
        )
        return response.choices[0].message.content or "No text was returned. Try asking a shorter question."
    except AuthenticationError:
        return "⚠️ Gemini rejected the API key. Check your .env file."
    except RateLimitError:
        return "⚠️ Gemini free-tier quota or rate limit reached. Check Google AI Studio usage and try again after the limit resets."
    except APIConnectionError:
        return "⚠️ Could not connect to Gemini. Check your internet connection."
    except APIStatusError as exc:
        return f"⚠️ Gemini API error (HTTP {exc.status_code}). Check model access and API settings."
    except Exception:
        return "⚠️ Unable to generate an AI response. Check your API configuration."

# ----------------- 1. Page Configuration ----------------- #
st.set_page_config(
    page_title="NutriBot — AI Food & Nutrition Intelligence",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- 2. Dataset Loader ----------------- #
_APP_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    dataset_file = os.path.join(_APP_DIR, "food_nutrition_dataset.csv")
    if not os.path.exists(dataset_file):
        import prepare_dataset
        prepare_dataset.build_unified_dataset()
    df = pd.read_csv(dataset_file)
    return df

df = load_data()

# ----------------- 3. Session State Initialization ----------------- #
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I'm **NutriBot**. Ask me about calories, macros, vitamins, diet plans or head-to-head comparisons across 2,395 foods.",
            "time": datetime.now().strftime("%I:%M %p").lstrip("0")
        }
    ]

if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ----------------- 4. Sidebar Controls & Exact Left-side Alignment ----------------- #
with st.sidebar:
    # Sidebar Brand Header with Food Logo
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:24px;">
        <div style="width:42px; height:42px; border-radius:12px; background:linear-gradient(135deg, #10B981 0%, #0D9488 100%); display:flex; align-items:center; justify-content:center; font-size:1.55rem; box-shadow:0 3px 10px rgba(16,185,129,0.22); flex-shrink:0;">
            🥗
        </div>
        <div>
            <div style="font-size:1.25rem; font-weight:800; color:#0F172A; letter-spacing:-0.02em; line-height:1.1;">NutriBot</div>
            <div style="font-size:0.75rem; color:#1E293B; font-weight:600; margin-top:2px;">Nutrition &amp; Dietary Intelligence</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Suggested Searches Section
    st.markdown('<div style="font-size:0.74rem; font-weight:750; text-transform:uppercase; letter-spacing:0.06em; color:#0F172A; margin-top:4px; margin-bottom:10px;">💡 SUGGESTED SEARCHES</div>', unsafe_allow_html=True)
    
    if st.button("🏆 Highest protein foods", key="btn_q1", use_container_width=True):
        st.session_state.quick_prompt = "Highest protein foods"
        st.rerun()
    if st.button("🥗 Low-carb snacks under 100 kcal", key="btn_q2", use_container_width=True):
        st.session_state.quick_prompt = "Low-carb snacks under 100 kcal"
        st.rerun()
    if st.button("🥬 Iron-rich vegetables", key="btn_q3", use_container_width=True):
        st.session_state.quick_prompt = "Iron-rich vegetables"
        st.rerun()
    if st.button("🥑 Build a keto day plan", key="btn_q4", use_container_width=True):
        st.session_state.quick_prompt = "Build a keto day plan"
        st.rerun()
    if st.button("🍌 Compare banana vs apple", key="btn_q5", use_container_width=True):
        st.session_state.quick_prompt = "Compare banana vs apple per 100 g"
        st.rerun()
    if st.button("🔥 Lowest calorie foods", key="btn_q6", use_container_width=True):
        st.session_state.quick_prompt = "Lowest calorie foods"
        st.rerun()

    st.markdown('<hr style="border:none; border-top:1px solid #E2E8F0; margin:16px 0 12px 0;">', unsafe_allow_html=True)

    # Gemini API Status
    api_ok = _api_key_configured()
    dot_color = "#10B981" if api_ok else "#EF4444"
    dot_label = f"API key configured · {GEMINI_MODEL}" if api_ok else "Gemini API key missing"
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">'
        f'<div style="width:9px;height:9px;border-radius:50%;background:{dot_color};flex-shrink:0;"></div>'
        f'<span style="font-size:0.78rem;font-weight:700;color:#0F172A;">{escape(dot_label)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if not api_ok:
        st.markdown(
            '<div style="font-size:0.74rem;color:#64748B;margin-bottom:10px;">'
            'Set <code>GEMINI_API_KEY</code> in the .env file and restart Streamlit.'
            '</div>',
            unsafe_allow_html=True,
        )

    if st.button("🗑️ Clear Chat History", key="btn_clear", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

# ----------------- 5. Bubble Alignment Flex Settings (Fixed: WhatsApp Standard) ----------------- #
user_flex = "row-reverse"
user_margin = "margin-left: auto !important; margin-right: 0 !important;"
user_radius = "16px 16px 4px 16px"
bot_flex = "row"
bot_margin = "margin-right: auto !important; margin-left: 0 !important;"
bot_radius = "16px 16px 16px 4px"

# ----------------- 6. Custom CSS (Dark Color Text for ALL) ----------------- #
custom_css = f"""
<style>
    /* ================= Global Base & Dark Text Enforcement ================= */
    .stApp {{
        background-color: #F4F7F6 !important;
        color: #0F172A !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
    }}
    
    /* Ensure all text across Streamlit elements defaults to crisp dark slate */
    .stApp p, .stApp span, .stApp label, .stApp li, .stApp div {{
        color: #0F172A !important;
    }}
    /* EXCEPT user chat bubble — force white text */
    .stApp .chat-row-user .bubble-user,
    .stApp .chat-row-user .bubble-user p,
    .stApp .chat-row-user .bubble-user span,
    .stApp .chat-row-user .bubble-user div {{
        color: #FFFFFF !important;
    }}

    header[data-testid="stHeader"] {{
        background-color: transparent !important;
    }}

    /* Main Container Padding — extra bottom space so last message clears the fixed search bar */
    .main .block-container {{
        max-width: 980px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 160px !important;
        margin-bottom: 0 !important;
    }}

    /* Force the app-level scroll container to have enough room */
    .stApp > section.main {{
        padding-bottom: 160px !important;
    }}

    /* Tabs content area extra bottom margin */
    div[data-testid="stTabs"] {{
        margin-bottom: 160px !important;
    }}

    /* ================= Left Sidebar Alignment & Styling ================= */
    section[data-testid="stSidebar"] {{
        background-color: #FFFFFF !important;
        border-right: 1.5px solid #E2E8F0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        background-color: #FFFFFF !important;
        padding: 1.5rem 1.1rem !important;
    }}

    /* Try Asking Buttons Left-Aligned Pill Style (Dark Bold Text) */
    section[data-testid="stSidebar"] div.stButton > button {{
        width: 100% !important;
        background-color: #FFFFFF !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 20px !important;
        color: #0F172A !important;
        font-size: 0.84rem !important;
        font-weight: 650 !important;
        padding: 8px 16px !important;
        margin-bottom: 6px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02) !important;
        transition: all 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button p {{
        color: #0F172A !important;
        font-weight: 650 !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button:hover {{
        border-color: #0FA483 !important;
        color: #064E3B !important;
        background-color: #F0FDF4 !important;
        box-shadow: 0 2px 6px rgba(15, 164, 131, 0.12) !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button:hover p {{
        color: #064E3B !important;
    }}

    /* ================= Hero Banner Card with Food Logo ================= */
    .hero-banner {{
        background: linear-gradient(100deg, #CEF3E5 0%, #D4EEF8 52%, #DEEEFB 100%) !important;
        border-radius: 22px !important;
        border: 1.5px solid rgba(255, 255, 255, 0.8) !important;
        padding: 22px 26px !important;
        margin-bottom: 20px !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.03) !important;
    }}
    .hero-top-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
    }}
    .hero-brand-group {{
        display: flex;
        align-items: center;
        gap: 14px;
    }}
    .hero-food-logo {{
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: linear-gradient(135deg, #10B981 0%, #0D9488 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.85rem;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
        flex-shrink: 0;
    }}
    .hero-title {{
        font-size: 2rem !important;
        font-weight: 850 !important;
        color: #064E3B !important;
        letter-spacing: -0.03em !important;
        line-height: 1.05 !important;
        margin: 0 !important;
    }}
    .hero-subtitle {{
        font-size: 0.90rem !important;
        color: #0F172A !important;
        font-weight: 650 !important;
        margin-top: 3px !important;
    }}
    .hero-status-pill {{
        background-color: #FFFFFF;
        border: 1.5px solid #0D9488;
        border-radius: 20px;
        padding: 6px 14px;
        font-size: 0.80rem;
        font-weight: 750;
        color: #064E3B !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    .hero-status-pill span {{
        color: #064E3B !important;
        font-weight: 750 !important;
    }}
    .hero-status-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #10B981;
    }}
    .hero-chips-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .hero-chip {{
        background-color: #FFFFFF;
        border: 1.5px solid #CBD5E1;
        border-radius: 20px;
        padding: 5px 13px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #0F172A !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    .hero-chip span {{
        font-size: 10px;
    }}

    /* ================= Clean High-Contrast Tabs (Dark Text) ================= */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
        gap: 28px !important;
        border-bottom: 2px solid #CBD5E1 !important;
        margin-bottom: 22px !important;
        padding-bottom: 0px !important;
    }}
    div[data-testid="stTabs"] [data-baseweb="tab"] {{
        padding: 8px 6px 12px 6px !important;
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 0.96rem !important;
        background-color: transparent !important;
        border: none !important;
        opacity: 1 !important;
    }}
    div[data-testid="stTabs"] [data-baseweb="tab"] * {{
        color: #0F172A !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stTabs"] [aria-selected="true"] {{
        color: #0A3E36 !important;
        font-weight: 850 !important;
        border-bottom: 3.5px solid #0FA483 !important;
    }}
    div[data-testid="stTabs"] [aria-selected="true"] * {{
        color: #0A3E36 !important;
        font-weight: 850 !important;
    }}

    /* ================= Chat Container (st.container) ================= */
    div[data-testid="stTabs"] div[data-testid="stTabContent"]:first-child > div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: transparent !important;
        border: none !important;
        border-radius: 0 !important;
        overflow: visible !important;
        margin-bottom: 0 !important;
    }}
    div[data-testid="stTabs"] div[data-testid="stTabContent"]:first-child > div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] > div {{
        padding: 0 !important;
        gap: 0 !important;
    }}
    div[data-testid="stTabs"] div[data-testid="stTabContent"]:first-child [data-testid="stVerticalBlock"] {{
        gap: 0 !important;
        padding-top: 0 !important;
        margin-top: 0 !important;
    }}

    /* ===== WHATSAPP-STYLE CHAT BUBBLES ===== */

    /* Base chat message reset (bot messages via st.chat_message) */
    div[data-testid="stChatMessage"] {{
        background-color: transparent !important;
        border: none !important;
        padding: 0 !important;
        margin-bottom: 10px !important;
        margin-top: 0 !important;
        gap: 8px !important;
        overflow: visible !important;
        flex-direction: row !important;
        justify-content: flex-start !important;
        max-width: 85% !important;
        margin-right: auto !important;
        margin-left: 0 !important;
    }}

    /* Hide the bot avatar */
    div[data-testid="stChatMessageAvatarAssistant"] {{
        display: none !important;
    }}
    div[data-testid="stChatMessageAvatarUser"] {{
        display: none !important;
    }}

    /* Bot bubble: white oval on left */
    div[data-testid="stChatMessage"] > div:last-child {{
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 20px 20px 20px 4px !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06) !important;
        padding: 12px 18px !important;
    }}
    div[data-testid="stChatMessage"] p,
    div[data-testid="stChatMessage"] span,
    div[data-testid="stChatMessage"] li {{
        color: #0F172A !important;
        font-size: 0.94rem !important;
        line-height: 1.6 !important;
        font-weight: 450 !important;
    }}
    div[data-testid="stChatMessage"] h1,
    div[data-testid="stChatMessage"] h2,
    div[data-testid="stChatMessage"] h3,
    div[data-testid="stChatMessage"] h4 {{
        color: #0F172A !important;
        font-weight: 800 !important;
    }}

    /* Thinking / Typing animation indicator */
    .thinking-bubble {{
        display: inline-flex !important;
        align-items: center !important;
        gap: 8px !important;
        color: #0F172A !important;
        font-weight: 600 !important;
        font-size: 0.90rem !important;
    }}
    .typing-indicator {{
        display: inline-flex !important;
        align-items: center !important;
        gap: 4px !important;
        margin-left: 2px !important;
    }}
    .typing-indicator span {{
        width: 6px !important;
        height: 6px !important;
        border-radius: 50% !important;
        background-color: #0FA483 !important;
        display: inline-block !important;
        animation: typingPulse 1.2s infinite ease-in-out both !important;
    }}
    .typing-indicator span:nth-child(1) {{ animation-delay: -0.32s !important; }}
    .typing-indicator span:nth-child(2) {{ animation-delay: -0.16s !important; }}
    .typing-indicator span:nth-child(3) {{ animation-delay: 0s !important; }}
    @keyframes typingPulse {{
        0%, 80%, 100% {{ transform: scale(0.5); opacity: 0.35; }}
        40% {{ transform: scale(1.15); opacity: 1; }}
    }}

    /* ---- USER (RIGHT): custom HTML bubble, right-aligned dark oval ---- */
    .chat-row-user {{
        display: flex !important;
        flex-direction: column !important;
        align-items: flex-end !important;
        margin-bottom: 10px !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        max-width: 72% !important;
        width: fit-content !important;
        float: right !important;
        clear: both !important;
    }}
    .bubble-user {{
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border-radius: 20px 20px 4px 20px !important;
        padding: 10px 18px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15) !important;
        font-size: 0.94rem !important;
        line-height: 1.5 !important;
        font-weight: 500 !important;
        word-wrap: break-word !important;
    }}
    .bubble-user, .bubble-user * {{
        color: #FFFFFF !important;
    }}

    /* Clearfix: ensure bot bubble below floated user bubble */
    div[data-testid="stChatMessage"] {{
        clear: both !important;
    }}
    div[data-testid="element-container"]:has(.chat-row-user) + div[data-testid="element-container"] {{
        clear: both !important;
    }}

    /* Timestamps */
    .msg-timestamp-bot {{
        font-size: 0.72rem;
        color: #94A3B8 !important;
        font-weight: 500;
        text-align: left;
        margin-top: 4px;
        padding-left: 2px;
    }}
    .msg-timestamp-user {{
        font-size: 0.72rem;
        color: #94A3B8 !important;
        font-weight: 500;
        text-align: right;
        margin-top: 4px;
    }}
    .chat-row-user .msg-timestamp-user,
    .chat-row-user .msg-timestamp-user * {{
        color: #94A3B8 !important;
    }}

    /* Clean Comparison Tables Inside Chat */
    div[data-testid="stChatMessage"] table {{
        width: 100% !important;
        border-collapse: collapse !important;
        margin: 10px 0 !important;
        border-radius: 8px !important;
        overflow: hidden !important;
        border: 1.5px solid #CBD5E1 !important;
    }}
    div[data-testid="stChatMessage"] th {{
        background-color: #E2E8F0 !important;
        color: #0F172A !important;
        font-weight: 750 !important;
        font-size: 0.88rem !important;
        padding: 8px 12px !important;
        text-align: left !important;
        border-bottom: 1.5px solid #CBD5E1 !important;
    }}
    div[data-testid="stChatMessage"] td {{
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        font-size: 0.88rem !important;
        font-weight: 550 !important;
        padding: 8px 12px !important;
        border-bottom: 1px solid #E2E8F0 !important;
        text-align: left !important;
    }}

    /* ================= Minimized Floating Searchbar & Footer Alignment (No Black Screen) ================= */
    /* Remove any dark/black background from footer and bottom containers */
    div[data-testid="stBottom"],
    div[data-testid="stBottom"] > div,
    div[data-testid="stBottomBlockContainer"],
    .stBottom,
    div[id="Bottom"],
    div[id="Bottom"] > div,
    [data-testid="stAppScrollToBottomContainer"] {{
        box-shadow: none !important;
        border: none !important;
    }}

    div[data-testid="stBottom"] {{
        position: fixed !important;
        bottom: 0px !important;
        left: 0px !important;
        right: 0px !important;
        z-index: 100 !important;
        background: linear-gradient(to bottom, rgba(244,247,246,0) 0%, rgba(244,247,246,1) 30%) !important;
        padding-top: 24px !important;
        padding-bottom: 10px !important;
        border-top: none !important;
        pointer-events: none !important;
    }}
    
    /* Minimized Width Container */
    div[data-testid="stBottom"] > div {{
        max-width: 580px !important;
        margin: 0 auto !important;
        padding: 0 !important;
        pointer-events: auto !important;
        background: transparent !important;
        background-color: transparent !important;
    }}

    div[data-testid="stBottomBlockContainer"] {{
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        background: transparent !important;
        background-color: transparent !important;
        pointer-events: auto !important;
    }}
    
    /* Searchbar styling (preserved exactly as requested) */
    div[data-testid="stChatInput"] {{
        border-radius: 28px !important;
        background-color: #FFFFFF !important;
        border: 1.5px solid #94A3B8 !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.08) !important;
        max-width: 580px !important;
        margin: 0 auto !important;
        pointer-events: auto !important;
    }}
    div[data-testid="stChatInput"]:focus-within {{
        border-color: #0FA483 !important;
        box-shadow: 0 0 0 2px rgba(15, 164, 131, 0.25), 0 4px 18px rgba(0, 0, 0, 0.08) !important;
    }}
    div[data-testid="stChatInput"] > div {{
        background-color: transparent !important;
        border: none !important;
    }}
    div[data-testid="stChatInput"] textarea {{
        color: #0F172A !important;
        font-size: 0.94rem !important;
        font-weight: 600 !important;
        background-color: transparent !important;
        padding-top: 8px !important;
        padding-bottom: 8px !important;
    }}
    div[data-testid="stChatInput"] textarea::placeholder {{
        color: #334155 !important;
        font-weight: 500 !important;
    }}
    div[data-testid="stChatInput"] button {{
        background-color: #0FA483 !important;
        color: #FFFFFF !important;
        border-radius: 50% !important;
        width: 32px !important;
        height: 32px !important;
        margin-right: 4px !important;
        pointer-events: auto !important;
    }}
    div[data-testid="stChatInput"] button svg {{
        fill: #FFFFFF !important;
        stroke: #FFFFFF !important;
    }}

    /* Perfectly Aligned Centered Footer Disclaimer (Dark Clear Text) */
    div[data-testid="stBottom"]::after {{
        content: "NutriBot gives nutritional estimates from its 2,395-item dataset. Verify important dietary requirements.";
        display: block;
        text-align: center;
        font-size: 0.74rem;
        color: #0F172A !important;
        font-weight: 650 !important;
        margin-top: 6px;
        letter-spacing: 0.15px;
        max-width: 580px;
        margin-left: auto;
        margin-right: auto;
        background: transparent !important;
        pointer-events: auto !important;
    }}

    /* Secondary White Cards & Form Controls */
    .white-card {{
        background-color: #FFFFFF;
        border: 1.5px solid #CBD5E1;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.02);
    }}
    .white-card p {{
        color: #1E293B !important;
        font-weight: 550 !important;
    }}
    .kpi-row {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
        gap: 12px;
        margin-bottom: 20px;
    }}
    .kpi-box {{
        background-color: #FFFFFF;
        border: 1.5px solid #CBD5E1;
        border-radius: 12px;
        padding: 14px 16px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.02);
    }}
    .kpi-box-lbl {{
        font-size: 0.74rem;
        font-weight: 750;
        text-transform: uppercase;
        color: #0F172A !important;
        margin-bottom: 4px;
        letter-spacing: 0.05em;
    }}
    .kpi-box-val {{
        font-size: 1.35rem;
        font-weight: 800;
        color: #064E3B !important;
    }}

    /* Streamlit Native Widgets Dark Text Enforcement */
    div[data-testid="stSelectbox"] label,
    div[data-testid="stMultiSelect"] label,
    div[data-testid="stSlider"] label,
    div[data-testid="stTextInput"] label {{
        color: #0F172A !important;
        font-weight: 750 !important;
        font-size: 0.92rem !important;
    }}
    div[data-testid="stSelectbox"] div[data-baseweb="select"] div,
    div[data-testid="stMultiSelect"] div[data-baseweb="select"] div,
    div[data-testid="stTextInput"] input {{
        color: #0F172A !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stTextInput"] input::placeholder {{
        color: #334155 !important;
        font-weight: 500 !important;
    }}
    div[data-testid="stMultiSelect"] span[data-baseweb="tag"] {{
        background-color: #E2E8F0 !important;
        color: #0F172A !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stMultiSelect"] span[data-baseweb="tag"] * {{
        color: #0F172A !important;
    }}
    div[data-testid="stSlider"] div {{
        color: #0F172A !important;
        font-weight: 650 !important;
    }}
    .stApp div.stButton > button {{
        color: #0F172A !important;
        font-weight: 700 !important;
        border: 1.5px solid #CBD5E1 !important;
    }}
    .stApp div.stButton > button p {{
        color: #0F172A !important;
        font-weight: 700 !important;
    }}
    .stApp div.stDownloadButton > button {{
        color: #0F172A !important;
        font-weight: 700 !important;
        border: 1.5px solid #CBD5E1 !important;
        background-color: #FFFFFF !important;
    }}
    .stApp div.stDownloadButton > button p {{
        color: #0F172A !important;
        font-weight: 700 !important;
    }}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ----------------- 7. NLP Query Processing Engine ----------------- #
STOPWORDS = {
    'what', 'can', 'you', 'do', 'for', 'me', 'how', 'is', 'are', 'the', 'a', 'an',
    'in', 'on', 'of', 'to', 'and', 'or', 'with', 'tell', 'show', 'give', 'about',
    'have', 'does', 'i', 'my', 'please', 'help', 'know', 'find', 'get', 'list',
    'some', 'any', 'much', 'many', 'good', 'food', 'foods', 'item', 'items', 'there',
    'like', 'would', 'could', 'want'
}

def clean_text(text):
    return text.strip().lower()

def clean_tokens(query):
    q = re.sub(r'[^\w\s]', ' ', query.lower())
    words = [w for w in q.split() if w not in STOPWORDS and len(w) > 2]
    return words

def find_best_food_match(query, dataframe):
    q = query.lower().strip()
    q_clean = re.sub(r'[^\w\s]', ' ', q).strip()
    
    for prefix in [
        'how many calories are in an', 'how many calories in an', 'how many calories are in a',
        'how many calories in a', 'calories in an', 'calories in a', 'calories in', 'calories of',
        'protein in', 'protein of', 'fat in', 'carbs in', 'nutrition of', 'nutrition in',
        'tell me about', 'show me', 'facts for', 'information on', 'what is the',
        'what are the', 'what is', 'what are', 'per 100 g', 'per 100g'
    ]:
        if q_clean.startswith(prefix):
            q_clean = q_clean[len(prefix):].strip()
        if q_clean.endswith(prefix):
            q_clean = q_clean[:-len(prefix)].strip()
        
    if not q_clean or len(q_clean) < 2:
        return None
        
    # 1. Exact match
    exact = dataframe[dataframe['food'].str.lower() == q_clean]
    if not exact.empty:
        return exact.iloc[0]
    
    # 2. Whole-word match, shortest string preferred
    contains_word = dataframe[dataframe['food'].str.lower().str.contains(rf'\b{re.escape(q_clean)}\b', regex=True)]
    if not contains_word.empty:
        return contains_word.assign(food_len=contains_word['food'].str.len()).sort_values('food_len').iloc[0]
        
    # 3. Direct substring match
    if len(q_clean) >= 3:
        contains_loose = dataframe[dataframe['food'].str.lower().str.contains(re.escape(q_clean), regex=False)]
        if not contains_loose.empty:
            return contains_loose.assign(food_len=contains_loose['food'].str.len()).sort_values('food_len').iloc[0]
            
    # 4. Token match
    tokens = clean_tokens(q_clean)
    if tokens:
        for t in tokens:
            t_match = dataframe[dataframe['food'].str.lower().str.contains(rf'\b{re.escape(t)}\b', regex=True)]
            if not t_match.empty:
                return t_match.assign(food_len=t_match['food'].str.len()).sort_values('food_len').iloc[0]
                
    return None

def generate_chatbot_response(user_input, dataframe, use_api=True, chat_history=None):
    raw_prompt = user_input.strip()
    prompt = clean_text(raw_prompt)
    
    if not prompt:
        return "Please ask a question or enter a food name to get started!"

    # ---- 0. General / conversational questions → Gemini directly ----
    # Detect non-nutrition queries and route them straight to Gemini
    GENERAL_TRIGGERS = {
        'what can you do', 'who are you', 'what are you', 'help me', 'how are you',
        'tell me about yourself', 'what is your name', 'your capabilities',
        'what do you know', 'can you help', 'introduce yourself', 'hello', 'hi ',
        'hey ', 'good morning', 'good afternoon', 'good evening', 'thanks', 'thank you',
        'explain', 'why is', 'how does', 'how do', 'what should i eat', 'is it healthy',
        'is it good', 'give me tips', 'suggest', 'recommend', 'what happens if',
        'difference between', 'benefits of', 'side effects', 'healthy diet',
        'weight loss', 'muscle gain', 'keto', 'vegan', 'vegetarian', 'diabetic',
    }
    is_general = any(trigger in prompt for trigger in GENERAL_TRIGGERS)
    # Also treat very short queries without food words as general
    food_keywords = {'calorie', 'protein', 'fat', 'carb', 'vitamin', 'mineral', 'nutrient',
                     'iron', 'calcium', 'sodium', 'potassium', 'fiber', 'sugar', 'kcal'}
    has_food_word = any(fw in prompt for fw in food_keywords)

    if is_general and not has_food_word and use_api and _api_key_configured():
        ai_reply = ask_gemini(raw_prompt, chat_history=chat_history)
        return f"🤖 *(powered by Gemini · {GEMINI_MODEL})*\n\n{ai_reply}"

    # 1. Low-Carb Snacks Under 100 kcal
    if ("low-carb snack" in prompt or "low carb snack" in prompt or ("snack" in prompt and "100" in prompt)) or prompt == "low-carb snacks under 100 kcal":
        filtered = dataframe[(dataframe['Caloric Value'] <= 100) & (dataframe['Carbohydrates'] <= 6.0) & (dataframe['Caloric Value'] > 10)].sort_values(by='Caloric Value').head(5)
        table = "| Snack Item | Food Group | Calories | Net Carbs | Protein | Fat |\n| :--- | :--- | :---: | :---: | :---: | :---: |\n"
        for _, r in filtered.iterrows():
            table += f"| **{r['food'].title()}** | {r['Food Group ID']} | **{r['Caloric Value']} kcal** | {r['Carbohydrates']} g | {r['Protein']} g | {r['Fat']} g |\n"
        return f"🥑 **Top Low-Carb Snacks Under 100 kcal:**\n\n{table}\n\n*These snacks keep insulin levels steady while fueling your energy.*"

    # 2. Iron-Rich Vegetables
    if "iron" in prompt and ("vegetable" in prompt or "produce" in prompt or "greens" in prompt):
        filtered = dataframe[dataframe['Food Group ID'] == 'Group 5'].sort_values(by='Iron', ascending=False).head(5)
        table = "| Vegetable / Produce | Iron (mg) | Calories | Vitamin C | Dietary Fiber |\n| :--- | :---: | :---: | :---: | :---: |\n"
        for _, r in filtered.iterrows():
            table += f"| **{r['food'].title()}** | **{r['Iron']} mg** | {r['Caloric Value']} kcal | {r['Vitamin C']} mg | {r['Dietary Fiber']} g |\n"
        return f"🥬 **Top Iron-Rich Vegetables & Produce (Group 5):**\n\n{table}\n\n*Tip: Consume iron-rich vegetables with Vitamin C to boost absorption!*"

    # 3. Keto Day Plan
    if "keto day plan" in prompt or "keto plan" in prompt or "build a keto" in prompt:
        return """🥑 **NutriBot 1-Day Keto Day Plan (Net Carbs < 20g):**

| Meal | Recommended Food Item | Group | Macros Breakdown |
| :--- | :--- | :--- | :--- |
| **Breakfast** | **Scrambled Eggs with Cheddar** | Group 1 | 310 kcal · 22g Protein · 24g Fat · 1.5g Carbs |
| **Lunch** | **Grilled Chicken Breast & Avocado Salad** | Group 3 | 420 kcal · 38g Protein · 28g Fat · 3.2g Carbs |
| **Snack** | **Roasted Almonds & String Cheese** | Group 4 | 180 kcal · 8g Protein · 15g Fat · 2.5g Carbs |
| **Dinner** | **Baked Salmon with Garlic Butter Spinach** | Group 1/5 | 490 kcal · 42g Protein · 34g Fat · 2.0g Carbs |

💡 **Daily Totals:** ~1,400 kcal · 110g Protein · 101g Fat · **9.2g Net Carbs**.
*Ketosis-optimized with high healthy fats, adequate protein, and ultra-low carbohydrates.*"""

    # 4. Comparisons (e.g. "compare banana vs apple per 100 g")
    comp_match = re.search(r'(?:compare|diff(?:erence)? between)?\s*([a-z0-9\s]+?)\s+(?:vs\.?|and|with)\s+([a-z0-9\s]+)', prompt)
    if comp_match:
        i1 = comp_match.group(1).replace("compare", "").replace("between", "").strip()
        i2 = comp_match.group(2).replace("per 100 g", "").replace("per 100g", "").replace("nutrition", "").strip()
        m1 = find_best_food_match(i1, dataframe)
        m2 = find_best_food_match(i2, dataframe)
        if m1 is not None and m2 is not None:
            n1 = m1['food'].title()
            n2 = m2['food'].title()
            c1 = m1['Caloric Value']
            c2 = m2['Caloric Value']
            p1 = m1['Protein']
            p2 = m2['Protein']
            carb1 = m1['Carbohydrates']
            carb2 = m2['Carbohydrates']
            fib1 = m1['Dietary Fiber']
            fib2 = m2['Dietary Fiber']
            pot1 = m1['Potassium']
            pot2 = m2['Potassium']

            takeaway = f"{n2} is lighter on calories and carbs; {n1} brings more potassium and protein." if c2 < c1 else f"{n1} is lighter on calories and carbs; {n2} brings more potassium and protein."

            return f"""**{n1} vs {n2}** (per 100 g)

| Nutrient | {n1} | {n2} |
| :--- | :---: | :---: |
| **Calories** | {c1} kcal | {c2} kcal |
| **Protein** | {p1} g | {p2} g |
| **Carbs** | {carb1} g | {carb2} g |
| **Fiber** | {fib1} g | {fib2} g |
| **Potassium** | {pot1} mg | {pot2} mg |

*{takeaway}*"""

    # 5. Rankings & Superlatives (Highest Protein, etc.)
    nutrient_map = {
        'protein': 'Protein', 'calorie': 'Caloric Value', 'calories': 'Caloric Value',
        'caloric': 'Caloric Value', 'fat': 'Fat', 'fiber': 'Dietary Fiber', 'carb': 'Carbohydrates',
        'carbs': 'Carbohydrates', 'sugar': 'Sugars', 'vitamin c': 'Vitamin C', 'vitamin b12': 'Vitamin B12',
        'iron': 'Iron', 'calcium': 'Calcium', 'potassium': 'Potassium', 'density': 'Nutrition Density'
    }
    for kw, col in nutrient_map.items():
        if kw in prompt and any(x in prompt for x in ['highest', 'top', 'rich', 'best', 'lowest', 'minimum', 'least']):
            asc = any(x in prompt for x in ['lowest', 'least', 'minimum'])
            ranked = dataframe.sort_values(by=col, ascending=asc).head(5)
            unit = "kcal" if col == 'Caloric Value' else ("g" if col in ['Protein', 'Fat', 'Carbohydrates', 'Dietary Fiber', 'Sugars'] else "mg")
            table = f"| Rank | Food Item | Group | {col} | Calories | Protein |\n| :---: | :--- | :--- | :---: | :---: | :---: |\n"
            for i, (_, r) in enumerate(ranked.iterrows(), 1):
                table += f"| #{i} | **{r['food'].title()}** | {r['Food Group ID']} | **{r[col]} {unit}** | {r['Caloric Value']} kcal | {r['Protein']} g |\n"
            return f"🏆 **Top 5 Foods with {'Lowest' if asc else 'Highest'} {col}:**\n\n{table}"

    # 6. Specific Food Lookup
    candidate = find_best_food_match(prompt, dataframe)
    if candidate is not None:
        return f"""### 🥗 **{candidate['food'].title()}** ({candidate['Food Group ID']})
| Calories | Protein | Total Fat | Net Carbs | Dietary Fiber | Sugars |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **{candidate['Caloric Value']} kcal** | **{candidate['Protein']}g** | **{candidate['Fat']}g** | **{candidate['Carbohydrates']}g** | **{candidate['Dietary Fiber']}g** | **{candidate['Sugars']}g** |

- **Key Minerals:** Potassium: {candidate['Potassium']}mg | Calcium: {candidate['Calcium']}mg | Iron: {candidate['Iron']}mg | Sodium: {candidate['Sodium']}mg
- **Vitamins:** Vitamin A: {candidate['Vitamin A']} | Vitamin C: {candidate['Vitamin C']}mg | Vitamin D: {candidate['Vitamin D']}
- 🏆 **Nutrition Density Score:** **{candidate['Nutrition Density']}**"""

    # ---- Gemini AI Fallback (unmatched nutrition queries) ----
    if use_api and _api_key_configured():
        # Attach nearest food context to ground the LLM
        close = find_best_food_match(raw_prompt, dataframe)
        food_ctx = ""
        if close is not None:
            food_ctx = (
                f"{close['food'].title()} (per 100 g): "
                f"{close['Caloric Value']} kcal, Protein {close['Protein']}g, "
                f"Fat {close['Fat']}g, Carbs {close['Carbohydrates']}g, "
                f"Fiber {close['Dietary Fiber']}g, Sugars {close['Sugars']}g, "
                f"Potassium {close['Potassium']}mg, Calcium {close['Calcium']}mg, "
                f"Iron {close['Iron']}mg, Vitamin C {close['Vitamin C']}mg."
            )
        ai_reply = ask_gemini(raw_prompt, food_context=food_ctx, chat_history=chat_history)
        return f"🤖 *(powered by Gemini · {GEMINI_MODEL})*\n\n{ai_reply}"

    return f"""🤖 I couldn't find a direct nutritional match for *"{raw_prompt}"*. 

Here are questions I can help you with:
- **Look up any food:** *"Calories in cheddar cheese"* or *"Nutrition of salmon"*
- **Compare foods:** *"Compare banana vs apple per 100 g"* or *"Salmon vs Chicken"*
- **Find best foods:** *"Highest protein foods"*, *"Low-carb snacks under 100 kcal"*, *"Iron-rich vegetables"*
- **Diet plans:** *"Build a keto day plan"*, *"Weight loss foods"*
"""

# ----------------- 8. Header Hero Card with Food Logo ----------------- #
hero_html = """
<div class="hero-banner">
    <div class="hero-top-row">
        <div class="hero-brand-group">
            <div class="hero-food-logo">🥗</div>
            <div>
                <h1 class="hero-title">NutriBot</h1>
                <div class="hero-subtitle">AI Food &amp; Nutrition Intelligence</div>
            </div>
        </div>
        <div class="hero-status-pill">
            <span class="hero-status-dot"></span>
            <span>2,395 Foods Indexed</span>
        </div>
    </div>
    <div class="hero-chips-row">
        <div class="hero-chip"><span style="color:#0FA483;">●</span> 2,395 Foods</div>
        <div class="hero-chip"><span style="color:#0284C7;">●</span> 34 Tracked Nutrients</div>
        <div class="hero-chip"><span style="color:#3B82F6;">●</span> Head-to-Head Compare</div>
        <div class="hero-chip"><span style="color:#D97706;">●</span> Keto &amp; Diet Plans</div>
        <div class="hero-chip"><span style="color:#DB2777;">●</span> Instant Answers</div>
    </div>
</div>
"""
st.markdown(hero_html, unsafe_allow_html=True)

# ----------------- 9. Navigation Tabs ----------------- #
tab1, tab2, tab3, tab4 = st.tabs(["NutriBot Chat", "Instant Food Lookup", "Dataset Explorer", "Nutrient Analytics"])

# ================= TAB 1: NutriBot Chat ================= #
with tab1:
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        time_str = msg.get("time", "4:18 PM")
        
        if role == "user":
            # User bubble: right-aligned dark oval
            st.markdown(f'''
            <div class="chat-row-user">
                <div class="bubble-user">{escape(content)}</div>
                <div class="msg-timestamp-user">{time_str} <span style="color:#2DD4BF; font-weight:800;">&#10003;&#10003;</span></div>
            </div>
            ''', unsafe_allow_html=True)
        else:
            # Bot bubble: left-aligned white oval — render with st.chat_message for markdown tables
            with st.chat_message(role, avatar="🥗"):
                st.markdown(content)
                st.markdown(f'<div class="msg-timestamp-bot">{time_str}</div>', unsafe_allow_html=True)

    # Active processing / thinking state inside Tab 1
    if st.session_state.get("pending_prompt"):
        pending_text = st.session_state.pending_prompt
        api_ready = _api_key_configured()
        label = f"Thinking with {GEMINI_MODEL}..." if api_ready else "NutriBot is analyzing..."
        
        with st.chat_message("assistant", avatar="🥗"):
            thinking_ph = st.empty()
            thinking_ph.markdown(
                f'''<div class="thinking-bubble">
                    <span>🥗 {escape(label)}</span>
                    <span class="typing-indicator"><span></span><span></span><span></span></span>
                </div>''',
                unsafe_allow_html=True
            )
            response = generate_chatbot_response(
                pending_text, df,
                use_api=api_ready,
                chat_history=st.session_state.messages[:-1]
            )
            thinking_ph.empty()

        now_str = datetime.now().strftime("%I:%M %p").lstrip("0")
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "time": now_str
        })
        st.session_state.pending_prompt = None
        st.rerun()

# ================= TAB 2: Instant Food Lookup ================= #
with tab2:
    st.markdown("""
    <div class="white-card">
        <h3 style="margin-top:0; color:#0F172A; font-weight:800;">🔍 Nutritional Fact Sheet Explorer</h3>
        <p style="color:#1E293B; font-size:0.92rem; font-weight:550; margin-bottom:0;">Search and select any food item from the 2,395 items database to view instant macronutrient and micronutrient profiles.</p>
    </div>
    """, unsafe_allow_html=True)
    
    selected_food = st.selectbox(
        "Choose or search food item:",
        options=sorted(df['food'].unique().tolist()),
        index=0
    )
    
    if selected_food:
        food_row = df[df['food'] == selected_food].iloc[0]
        
        st.markdown(f"""
        <div class="kpi-row">
            <div class="kpi-box">
                <div class="kpi-box-lbl">Calories</div>
                <div class="kpi-box-val">{food_row['Caloric Value']} <span style="font-size:0.8rem; font-weight:600; color:#1E293B;">kcal</span></div>
            </div>
            <div class="kpi-box">
                <div class="kpi-box-lbl">Protein</div>
                <div class="kpi-box-val">{food_row['Protein']} <span style="font-size:0.8rem; font-weight:600; color:#1E293B;">g</span></div>
            </div>
            <div class="kpi-box">
                <div class="kpi-box-lbl">Total Fat</div>
                <div class="kpi-box-val">{food_row['Fat']} <span style="font-size:0.8rem; font-weight:600; color:#1E293B;">g</span></div>
            </div>
            <div class="kpi-box">
                <div class="kpi-box-lbl">Carbohydrates</div>
                <div class="kpi-box-val">{food_row['Carbohydrates']} <span style="font-size:0.8rem; font-weight:600; color:#1E293B;">g</span></div>
            </div>
            <div class="kpi-box">
                <div class="kpi-box-lbl">Density Score</div>
                <div class="kpi-box-val">{food_row['Nutrition Density']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col_c1, col_c2 = st.columns([1, 1])
        with col_c1:
            st.markdown("#### 🥗 Macronutrient Distribution")
            macro_data = pd.DataFrame({
                "Nutrient": ["Protein", "Total Fat", "Carbs", "Fiber", "Sugars"],
                "Grams": [
                    float(food_row['Protein']),
                    float(food_row['Fat']),
                    float(food_row['Carbohydrates']),
                    float(food_row['Dietary Fiber']),
                    float(food_row['Sugars'])
                ]
            })
            chart = alt.Chart(macro_data).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
                x=alt.X('Nutrient:N', sort=None, axis=alt.Axis(labelColor='#0F172A', titleColor='#0F172A')),
                y=alt.Y('Grams:Q', axis=alt.Axis(labelColor='#0F172A', titleColor='#0F172A')),
                color=alt.value('#0FA483')
            ).properties(height=260, background='transparent').configure_view(strokeWidth=0)
            st.altair_chart(chart, use_container_width=True)

        with col_c2:
            st.markdown("#### 🔬 Micronutrients & Minerals")
            micro_data = pd.DataFrame([
                {"Nutrient": "Vitamin A", "Amount": str(food_row['Vitamin A'])},
                {"Nutrient": "Vitamin C", "Amount": f"{food_row['Vitamin C']} mg"},
                {"Nutrient": "Vitamin D", "Amount": str(food_row['Vitamin D'])},
                {"Nutrient": "Vitamin E", "Amount": f"{food_row['Vitamin E']} mg"},
                {"Nutrient": "Calcium", "Amount": f"{food_row['Calcium']} mg"},
                {"Nutrient": "Iron", "Amount": f"{food_row['Iron']} mg"},
                {"Nutrient": "Potassium", "Amount": f"{food_row['Potassium']} mg"},
                {"Nutrient": "Sodium", "Amount": f"{food_row['Sodium']} mg"},
                {"Nutrient": "Cholesterol", "Amount": f"{food_row['Cholesterol']} mg"},
                {"Nutrient": "Water", "Amount": f"{food_row['Water']}%"}
            ])
            st.dataframe(micro_data, use_container_width=True, hide_index=True)

# ================= TAB 3: Dataset Explorer ================= #
with tab3:
    st.markdown("""
    <div class="white-card">
        <h3 style="margin-top:0; color:#0F172A; font-weight:800;">📊 Consolidated Food Dataset Explorer</h3>
        <p style="color:#1E293B; font-size:0.92rem; font-weight:550; margin-bottom:0;">Filter, search, and export clean records across all 5 consolidated food group datasets.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        grp_filter = st.multiselect(
            "Filter Food Groups:",
            options=sorted(df['Food Group ID'].unique().tolist()),
            default=sorted(df['Food Group ID'].unique().tolist())
        )
    with col_f2:
        max_cal = st.slider("Maximum Calories (kcal):", min_value=0, max_value=int(df['Caloric Value'].max()), value=1000)
    with col_f3:
        min_prot = st.slider("Minimum Protein (g):", min_value=0.0, max_value=float(df['Protein'].max()), value=0.0)
        
    search_keyword = st.text_input("🔍 Filter by food name keyword:", placeholder="e.g. apple, salmon, cheese...")
    
    filtered_df = df[
        (df['Food Group ID'].isin(grp_filter)) &
        (df['Caloric Value'] <= max_cal) &
        (df['Protein'] >= min_prot)
    ]
    if search_keyword.strip():
        filtered_df = filtered_df[filtered_df['food'].str.lower().str.contains(search_keyword.strip().lower(), regex=False)]
        
    st.markdown(f"**Showing <span style='color:#064E3B; font-weight:800;'>{len(filtered_df):,}</span> matching food items out of {len(df):,} total**", unsafe_allow_html=True)
    st.dataframe(filtered_df, use_container_width=True, height=360)
    
    csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Dataset as CSV",
        data=csv_bytes,
        file_name="nutribot_food_nutrition_export.csv",
        mime="text/csv",
        use_container_width=True
    )

# ================= TAB 4: Nutrient Analytics ================= #
with tab4:
    st.markdown("""
    <div class="white-card">
        <h3 style="margin-top:0; color:#0F172A; font-weight:800;">📈 Cross-Group Nutrient Analytics</h3>
        <p style="color:#1E293B; font-size:0.92rem; font-weight:550; margin-bottom:0;">Compare averages and macro patterns across all 5 distinct food categories to identify the highest density sources.</p>
    </div>
    """, unsafe_allow_html=True)
    
    metric_choice = st.selectbox(
        "Select nutrient parameter to compare:",
        ["Caloric Value", "Protein", "Fat", "Carbohydrates", "Dietary Fiber", "Nutrition Density", "Sodium", "Cholesterol"]
    )
    
    group_means = df.groupby(["Food Group ID", "Food Group Category"])[metric_choice].mean().reset_index()
    group_means.columns = ["Group", "Category", f"Avg {metric_choice}"]
    
    col_ch, col_tb = st.columns([3, 2])
    with col_ch:
        st.markdown(f"#### 📊 Average {metric_choice} by Group")
        chart_means = alt.Chart(group_means).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
            x=alt.X('Group:N', axis=alt.Axis(labelColor='#0F172A', titleColor='#0F172A')),
            y=alt.Y(f'Avg {metric_choice}:Q', axis=alt.Axis(labelColor='#0F172A', titleColor='#0F172A')),
            color=alt.value('#0FA483'),
            tooltip=['Group', 'Category', f'Avg {metric_choice}']
        ).properties(height=280, background='transparent').configure_view(strokeWidth=0)
        st.altair_chart(chart_means, use_container_width=True)
        
    with col_tb:
        st.markdown("#### 📋 Category Summary")
        st.dataframe(group_means, use_container_width=True, hide_index=True)

# ================= 10. Minimized Floating Bottom Input Bar ================= #
user_query = st.chat_input("Ask NutriBot anything — food, nutrition, or general questions...")

prompt_to_process = None
if st.session_state.quick_prompt:
    prompt_to_process = st.session_state.quick_prompt
    st.session_state.quick_prompt = None
elif user_query:
    prompt_to_process = user_query

if prompt_to_process:
    now_str = datetime.now().strftime("%I:%M %p").lstrip("0")
    st.session_state.messages.append({
        "role": "user",
        "content": prompt_to_process,
        "time": now_str
    })
    st.session_state.pending_prompt = prompt_to_process
    st.rerun()

if __name__ == "__main__":
    pass