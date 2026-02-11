import streamlit as st
from datetime import datetime
from app.dynamic_chatbot_new import ChatIPPBot
import time
import re

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(page_title="PIPE Chatbot", layout="wide")
st.title("PIPE — Partner Strategy Chatbot 🤖")

# -----------------------------
# Init session
# -----------------------------
if "chatbot" not in st.session_state:
    st.session_state.chatbot = ChatIPPBot()
    st.session_state.collected = {}
    st.session_state.chat_history = []
    st.session_state.step = "intro"

chatbot = st.session_state.chatbot
collected = st.session_state.collected
chat_history = st.session_state.chat_history


# -----------------------------
# Typing animation
# -----------------------------
def bot_typing(message="PIPE is typing", duration=0.8):
    placeholder = st.empty()
    steps = int(duration / 0.25)
    for i in range(steps):
        placeholder.markdown(f"*{message}{'.' * (i % 4)}*")
        time.sleep(0.25)
    placeholder.empty()


# -----------------------------
# Render history
# -----------------------------
for msg in chat_history:
    if msg["sender"] == "bot":
        st.markdown(
            f"<div style='background:#f1f1f1;padding:10px;border-radius:12px;max-width:70%'>"
            f"<b>PIPE:</b> {msg['message']}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div style='background:#d1e7dd;padding:10px;border-radius:12px;max-width:70%;margin-left:30%'>"
            f"<b>You:</b> {msg['message']}</div>",
            unsafe_allow_html=True,
        )


# -----------------------------
# Auto start bot
# -----------------------------
if not chat_history:
    bot_typing()
    first_msg = chatbot.get_bot_prompt("intro", collected)
    chat_history.append({"sender": "bot", "message": first_msg})
    st.rerun()


# -----------------------------
# Input
# -----------------------------
user_message = st.chat_input("Type your message...")


if user_message:
    chat_history.append({"sender": "user", "message": user_message})
    bot_typing()

    step = st.session_state.step

    # ---------------- INTRO ----------------
    if step == "intro":
        collected["user_name"] = user_message
        reply = chatbot.get_bot_prompt("user_name", collected)
        st.session_state.step = "company_domain"

    # ---------------- DOMAIN ----------------
    elif step == "company_domain":
        collected["company_domain"] = user_message
        reply = chatbot.get_bot_prompt("company_domain", collected)
        st.session_state.step = "product_focus"

    # ---------------- PRODUCT ----------------
    elif step == "product_focus":
        collected["product_focus"] = user_message
        reply = chatbot.get_bot_prompt("product_focus", collected)

        mirror = chatbot.get_mirror_data(collected["company_domain"])
        collected.update(mirror)

        st.session_state.step = "mirroring"

    # ---------------- MIRROR ----------------
    elif step == "mirroring":
        collected["customer_focus"] = user_message
        reply = chatbot.get_bot_prompt("mirroring", collected)
        st.session_state.step = "customer_focus"

    # ---------------- CUSTOMER ----------------
    elif step == "customer_focus":
        collected["customer_focus"] = user_message
        reply = chatbot.get_bot_prompt("customer_focus", collected)
        st.session_state.step = "geographic_focus"

    # ---------------- GEO ----------------
    elif step == "geographic_focus":
        collected["geographic_focus"] = user_message
        reply = chatbot.get_bot_prompt("geographic_focus", collected)
        st.session_state.step = "partner_types"

    # ---------------- PARTNER TYPES ----------------
    elif step == "partner_types":
        collected["partner_types"] = user_message
        reply = chatbot.get_bot_prompt("partner_types", collected)
        st.session_state.step = "industries"

    # ---------------- INDUSTRIES ----------------
    elif step == "industries":
        collected["industries"] = user_message
        reply = chatbot.get_bot_prompt("industries", collected)
        st.session_state.step = "sales_motion"

    # ---------------- SALES MOTION ----------------
    elif step == "sales_motion":
        collected["sales_motion"] = user_message
        reply = chatbot.get_bot_prompt("sales_motion", collected)
        st.session_state.step = "preview"

    # ---------------- PREVIEW ----------------
    elif step == "preview":
        preview = chatbot.generate_preview(collected)
        gpb = preview["gpb_preview"]
        tpp = preview["tpp_preview"]

        reply = (
            f"✅ **Your IPP Preview is Ready!**\n\n"
            f"**GPB**\n"
            f"- Revenue / Partner: {gpb['target_annual_sourced_revenue_per_partner']}\n"
            f"- Activation Rate: {gpb['expected_activation_rate']}\n"
            f"- Deal Size: {gpb['avg_deal_size']}\n"
            f"- Time to First Deal: {gpb['time_to_first_deal']}\n\n"
            f"**TPP**\n"
            f"- Target Pool: {tpp['target_partner_pool']}\n"
            f"- Rationale: {tpp['rationale']}\n\n"
            f"Would you like me to email this to you?"
        )

        st.session_state.step = "email_capture"

    # ---------------- EMAIL ----------------
    elif step == "email_capture":
        if not re.match(r"[^@]+@[^@]+\.[^@]+", user_message):
            reply = "Please enter a valid email address 🙂"
        else:
            collected["email"] = user_message
            chatbot.send_email_summary(collected, user_message)
            reply = "📧 Sent! Would you like to schedule a 15-min walkthrough?"
            st.session_state.step = "meeting_schedule"

    # ---------------- MEETING ----------------
    elif step == "meeting_schedule":
        if "yes" in user_message.lower():
            reply = "Great! Please share a date (YYYY-MM-DD)."
            st.session_state.step = "meeting_date"
        else:
            reply = "No problem 🙂 You're all set for now."
            st.session_state.step = "complete"

    # ---------------- MEETING DATE ----------------
    elif step == "meeting_date":
        try:
            date = datetime.strptime(user_message, "%Y-%m-%d")
            chatbot.schedule_meeting(collected, collected["email"], date)
            reply = "🎯 Meeting scheduled and invite sent!"
            st.session_state.step = "complete"
        except:
            reply = "Please use format YYYY-MM-DD."

    else:
        reply = "You're all set 🚀"

    chat_history.append({"sender": "bot", "message": reply})
    st.rerun()
