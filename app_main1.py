import streamlit as st
from app.dynamic_chatbot_final0_1 import IPPChatbot
from app.user_data import get_collected, save_info
from utils.email_utils import send_email
from datetime import date, timedelta, datetime
import pytz

# --------------------------------
# PAGE CONFIG
# --------------------------------
st.set_page_config(page_title="PIPE – IPP Builder", layout="centered")

# --------------------------------
# INIT
# --------------------------------
if "chatbot" not in st.session_state:
    st.session_state.chatbot = IPPChatbot()

chatbot = st.session_state.chatbot
collected = get_collected()

# --------------------------------
# CURRENT STEP
# --------------------------------
current_step = chatbot.get_current_step(collected)

# --------------------------------
# PROGRESS
# --------------------------------
progress_map = {
    "company_domain": 0.1,
    "product_focus": 0.2,
    "mirroring_complete": 0.5,
    "ipp_quick_build": 0.8,
    "preview_output": 0.9,
    "email_capture": 1.0,
    "done": 1.0
}
st.progress(progress_map.get(current_step, 0.0), text="Progress")

# --------------------------------
# SCREEN 1 — QUICK START
# --------------------------------
if current_step in ["company_domain", "product_focus"]:
    st.header("Let’s Build Your Ideal Partner Profile (IPP) in Minutes")
    st.caption("Get a personalized partner strategy preview in ~1–3 minutes.")

    with st.form("screen_1"):
        domain = st.text_input("Company website / domain", placeholder="example.com")
        product = st.text_input("Product or solution you want partners for",
                                placeholder="Cloud security platform")

        submitted = st.form_submit_button("Continue")

        if submitted:
            if not domain.strip():
                st.error("Please enter a valid domain.")
            else:
                clean_domain = domain.replace("https://", "").replace("http://", "").strip()
                save_info("company_domain", clean_domain)
                save_info("product_focus", product)
                st.rerun()

# --------------------------------
# SCREEN 2 — MIRROR PROGRAM
# --------------------------------
elif current_step == "mirroring_complete":
    st.header("Here’s what we already know about your partner program")

    if "ai_mirror" not in st.session_state:
        with st.spinner("Analyzing your partner ecosystem..."):
            st.session_state.ai_mirror = chatbot.get_mirror_data(collected["company_domain"])

    mirror = st.session_state.ai_mirror

    PROGRAM_TYPES = ["Referral", "Reseller", "MSP", "SI / Consulting",
                     "Technology / ISV Alliances", "Distributor-led"]
    MOTIONS = ["Co-sell", "Sell-through", "Sell-with", "Services-led", "Marketplace"]
    TARGETS = ["SMB", "Mid-market", "Enterprise", "Public sector"]
    REGIONS = ["US/Canada", "UK/EU", "APAC", "Global"]

    col1, col2 = st.columns(2)
    with col1:
        program_type = st.selectbox("Partner program type", PROGRAM_TYPES,
                                    index=PROGRAM_TYPES.index(mirror.get("program_type", "MSP"))
                                    if mirror.get("program_type") in PROGRAM_TYPES else 0)
        motion = st.selectbox("Primary sales motion", MOTIONS,
                              index=MOTIONS.index(mirror.get("motion", "Co-sell"))
                              if mirror.get("motion") in MOTIONS else 0)

    with col2:
        target_customer = st.selectbox("Target customer", TARGETS,
                                       index=TARGETS.index(mirror.get("target_customer", "Enterprise"))
                                       if mirror.get("target_customer") in TARGETS else 0)
        region = st.selectbox("Primary region", REGIONS,
                              index=REGIONS.index(mirror.get("region", "Global"))
                              if mirror.get("region") in REGIONS else 0)

    buyer = st.text_input("Primary buyer / use case", value=mirror.get("buyer", "IT Leaders"))

    if st.button("Looks right — continue", type="primary"):
        save_info("partner_program_type", program_type)
        save_info("sales_motion", motion)
        save_info("target_customer", target_customer)
        save_info("region", region)
        save_info("buyer", buyer)
        save_info("mirroring_complete", True)
        st.rerun()

# --------------------------------
# SCREEN 3 — IPP QUICK BUILD
# --------------------------------
elif current_step == "ipp_quick_build":
    st.header("Define Your Ideal Partner Profile")
    st.caption("This helps us identify the right partners and size your market.")

    with st.form("ipp_quick_build_form"):
        partner_types = st.multiselect(
            "Partner types you want to recruit",
            ["MSP", "SI / Consulting", "Referral", "Reseller", "Technology / ISV Alliances"],
            default=["MSP", "SI / Consulting"]
        )

        tech_focus = st.text_input("Technology focus / expertise required")
        other_products = st.text_input("Other products in their tech stack")

        customer_focus = st.multiselect(
            "Partner's ideal customer profile",
            ["SMB", "Mid-market", "Enterprise", "Public sector"],
            default=["Mid-market", "Enterprise"]
        )

        regions = st.multiselect(
            "Geographic requirements",
            ["US/Canada", "UK/EU", "APAC", "Global"],
            default=["US/Canada", "UK/EU"]
        )

        industries = st.text_input("Relevant industries (optional)",
                                   value="Healthcare + Financial Services")

        submitted = st.form_submit_button("Continue")

        if submitted:
            save_info("partner_types", partner_types)
            save_info("geographic_focus", regions)
            save_info("customer_focus", " + ".join(customer_focus))
            save_info("industries", industries)
            save_info("ipp_quick_build", True)
            st.rerun()

# --------------------------------
# SCREEN 4 — PREVIEW
# --------------------------------
elif current_step == "preview_output":
    st.header("Your IPP Preview is Ready")
    st.caption("Here’s what we’ll use for your preliminary PIPE search.")

    preview = chatbot.generate_preview(collected) or {}

    st.markdown("### Ideal Partner Profile Summary")
    ipp = preview.get("ideal_partner_profile", {})
    for k, v in ipp.items():
        st.write(f"**{k.replace('_',' ').title()}:** {v}")

    st.markdown("### Good Partner Benchmark (GPB)")
    gpb = preview.get("gpb_preview", {})
    for k, v in gpb.items():
        st.write(f"**{k.replace('_',' ').title()}:** {v}")

    st.markdown("### Target Partner Pool (TPP)")
    tpp = preview.get("tpp_preview", {})
    for k, v in tpp.items():
        st.write(f"**{k.replace('_',' ').title()}:** {v}")

    st.markdown("---")
    if st.button("Looks good — Continue", type="primary"):
        save_info("preview_output", True)
        st.rerun()

# --------------------------------
# SCREEN 5 — EMAIL / MEETING
# --------------------------------
elif current_step == "email_capture":
    st.header("Want your TAM + Partner Matches?")
    st.caption("Choose how you’d like to continue.")

    email = st.text_input("Your work email")

    action = st.radio(
        "Next step",
        ["📩 Get IPP summary by email", "📅 Schedule a meeting"]
    )

    if action == "📩 Get IPP summary by email":
        email_preview = chatbot.generate_email_summary(collected)
        st.text_area("IPP Summary Preview", email_preview, height=300, disabled=True)

    meeting_date = None
    if action == "📅 Schedule a meeting":
        today = date.today()
        meeting_date = st.date_input(
            "Select a meeting date",
            min_value=today,
            max_value=today + timedelta(days=7)
        )

    button_label = "Send my IPP summary" if action.startswith("📩") else "Confirm meeting"

    if st.button(button_label, type="primary"):
        if not email.strip():
            st.error("Please enter a valid email.")
            st.stop()

        try:
            if action.startswith("📩"):
                chatbot.send_email_summary(collected, email)
                st.success(f"IPP summary sent to {email} 📩")

            else:
                meeting_datetime = datetime.combine(
                    meeting_date,
                    datetime.strptime("15:00", "%H:%M").time()
                ).replace(tzinfo=pytz.timezone("Asia/Kolkata"))

                chatbot.schedule_meeting(collected, email, meeting_datetime)
                st.success("Meeting scheduled ✅ Check your email.")

            save_info("email_capture", True)
            save_info("done", True)
            st.rerun()

        except Exception as e:
            st.error(f"Action failed: {e}")

# --------------------------------
# FINAL SCREEN — DONE
# --------------------------------
elif current_step == "done":
    st.header("🎉 You're All Set!")

    st.markdown(
        """
        Thanks for building your Ideal Partner Profile with PIPE.

        ✅ Your IPP preview is complete  
        ✅ GPB + TPP estimates are ready  
        ✅ Your next step has been sent  

        Our team will use this to show:
        - Your partner TAM  
        - Example partner matches  
        - Whitespace opportunities  

        If you booked a meeting, check your inbox for the invite.

        ---
        **See you soon 👋 — Team PIPE**
        """
    )

    if st.button("Start Over"):
        st.session_state.clear()
        st.rerun()
