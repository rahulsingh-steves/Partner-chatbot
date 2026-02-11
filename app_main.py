# app.py
import streamlit as st
from app.dynamic_chatbot_final import IPPChatbot
from app.user_data import get_collected, save_info
from utils.email_utils import send_email
from datetime import date, timedelta
import datetime
import pytz


# Initialize chatbot in session state
if "chatbot" not in st.session_state:
    st.session_state.chatbot = IPPChatbot()

chatbot = st.session_state.chatbot
collected = get_collected()

# -----------------------------
# Determine current step
# -----------------------------
current_step = chatbot.get_current_step(collected)

# -----------------------------
# Progress indicator
# -----------------------------
progress_map = {
    "company_domain": 0.1,
    "product_focus": 0.2,
    "mirroring_complete": 0.5,
    "ipp_quick_build": 0.8,
    "preview_output": 1.0
}
st.progress(progress_map.get(current_step, 0.0), text="Progress")

# -----------------------------
# SCREEN 1: QUICK START
# -----------------------------
if current_step in ["company_domain", "product_focus"]:
    st.header("Let’s Build Your Ideal Partner Profile (IPP) in Minutes")
    with st.form("screen_1"):
        domain = st.text_input("Company website / domain", placeholder="example.com")
        product = st.text_input("Product or solution you want partners for", placeholder="Cloud security platform")
        submitted = st.form_submit_button("Continue")

        if submitted:
            if not domain.strip():
                st.error("Please enter a valid domain")
            else:
                clean_domain = domain.replace("https://", "").replace("http://", "").strip()
                save_info("company_domain", clean_domain)
                save_info("product_focus", product)
                st.rerun()

# -----------------------------
# SCREEN 2: AI MIRRORING
# -----------------------------
elif current_step == "mirroring_complete":
    st.header("Here’s what we already know about your partner program")

    if "ai_mirror" not in st.session_state:
        with st.spinner("Analyzing your partner ecosystem..."):
            st.session_state.ai_mirror = chatbot.get_mirror_data(collected["company_domain"])

    mirror = st.session_state.ai_mirror

    PROGRAM_TYPES = ["Referral", "Reseller", "MSP", "SI / Consulting", "Technology / ISV Alliances", "Distributor-led"]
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

    if st.button("Looks right — continue"):
        save_info("partner_program_type", program_type)
        save_info("sales_motion", motion)
        save_info("target_customer", target_customer)
        save_info("region", region)
        save_info("buyer", buyer)
        save_info("mirroring_complete", True)
        st.rerun()

# -----------------------------
# SCREEN 3: IPP QUICK BUILD
# -----------------------------
elif current_step == "ipp_quick_build":
    st.header("Define Your Ideal Partner Profile")
    st.subheader("This helps us identify the right partner types and size of your target pool.")
    with st.form("ipp_quick_build_form"):
        partner_types = st.multiselect("Partner types you want to recruit",
                                       ["MSP", "SI / Consulting", "Referral", "Reseller", "Technology / ISV Alliances"],
                                       default=["MSP", "SI / Consulting"])
        tech_focus = st.text_input("Technology focus / expertise required")
        other_products = st.text_input("Other products in their tech stack")
        customer_focus = st.multiselect("Partner's ideal customer profile",
                                        ["SMB", "Mid-market", "Enterprise", "Public sector"],
                                        default=["Mid-market", "Enterprise"])
        regions = st.multiselect("Geographic requirements", ["US/Canada", "UK/EU", "APAC", "Global"],
                                 default=["US/Canada", "UK/EU"])
        industries = st.text_input("Relevant industries (optional)", value="Healthcare + Financial Services")
        submitted = st.form_submit_button("Continue")

        if submitted:
            save_info("partner_types", partner_types)
            save_info("geographic_focus", regions)
            save_info("customer_focus", " + ".join(customer_focus))
            save_info("industries", industries)
            save_info("ipp_quick_build", True)
            st.rerun()

# -----------------------------
# SCREEN 4: PREVIEW OUTPUT
# -----------------------------
# -----------------------------
# SCREEN 4: PREVIEW OUTPUT
# -----------------------------


    # -----------------------------
    # TARGET PARTNER POOL (TPP) - PREVIEW
    # -----------------------------


# -----------------------------
# SCREEN 4: PREVIEW OUTPUT
# -----------------------------
elif current_step == "preview_output":
    st.header("Your IPP Preview is Ready")
    st.subheader("Here’s what we’ll use when we run your preliminary PIPE search.")

    # Safely generate preview
    preview = chatbot.generate_preview(collected) or {}

    # -----------------------------
    # IDEAL PARTNER PROFILE (IPP)
    # -----------------------------
    st.markdown("### Ideal Partner Profile Summary")
    ipp = preview.get("ideal_partner_profile", {})
    if ipp:
        for k, v in ipp.items():
            st.write(f"**{k.replace('_', ' ').title()}:** {v}")
    else:
        st.warning("Ideal Partner Profile data not available.")

    # -----------------------------
    # GOOD PARTNER BENCHMARK (GPB) - QUICK ESTIMATE
    # -----------------------------
    st.markdown("### Good Partner Benchmark (GPB) - Quick Estimate")
    gpb = preview.get("gpb_preview", {})
    if gpb:
        st.write(f"**Target annual sourced revenue per partner:** {gpb.get('target_annual_sourced_revenue_per_partner', '$0')}")
        st.write(f"**Expected activation rate:** {gpb.get('expected_activation_rate', '0%')}")
        st.write(f"**Avg deal size:** {gpb.get('avg_deal_size', '$0')}")
        st.write(f"**Time-to-first-deal:** {gpb.get('time_to_first_deal', '0 months')}")
        st.write(f"**Result:** {gpb.get('result', 'N/A')}")
        st.write(f"**Confidence:** {gpb.get('confidence', 'N/A')}")
    else:
        st.warning("GPB preview data not available.")

    # -----------------------------
    # TARGET PARTNER POOL (TPP) - PREVIEW
    # -----------------------------
    st.markdown("### Target Partner Pool (TPP) - Preview")
    tpp = preview.get("tpp_preview", {})
    if tpp:
        for k, v in tpp.items():
            st.write(f"**{k.replace('_', ' ').title()}:** {v}")
    else:
        st.warning("TPP preview data not available.")

    # -----------------------------
    # BUTTON TO MOVE TO NEXT SCREEN (Email Capture)
    # -----------------------------
    st.markdown("---")
    if st.button("Looks good — Show my TAM + IPP Summary"):
        save_info("preview_output", True)  # mark this step complete
        st.rerun()




# -----------------------------
# SCREEN 5: EMAIL CAPTURE + CTA
# -----------------------------
# -----------------------------
# SCREEN 5: EMAIL CAPTURE + CTA
# -----------------------------
# SCREEN 5: EMAIL CAPTURE / SUMMARY
elif current_step == "email_capture":
    st.header("Next step")
    st.subheader("Choose how you’d like to continue.")

    email = st.text_input("Your work email")

    action = st.radio(
        "What would you like to do?",
        ["📩 Get IPP summary by email", "📅 Schedule a meeting"]
    )

    # -----------------------------
    # OPTION 1: EMAIL SUMMARY
    # -----------------------------
    if action == "📩 Get IPP summary by email":
        email_preview = chatbot.generate_email_summary(collected)
        st.text_area(
            "IPP Summary Preview",
            value=email_preview,
            height=350,
            disabled=True
        )

    # -----------------------------
    # OPTION 2: MEETING DATE PICKER
    # -----------------------------
    meeting_date = None
    if action == "📅 Schedule a meeting":
        today = date.today()
        meeting_date = st.date_input(
            "Select a meeting date (next 7 days)",
            min_value=today,
            max_value=today + timedelta(days=7)
        )

    # -----------------------------
    # CTA BUTTON
    # -----------------------------
    button_label = (
        "Send my IPP summary"
        if action == "📩 Get IPP summary by email"
        else "Confirm meeting"
    )

    if st.button(button_label):
        if not email.strip():
            st.error("Please enter a valid email address.")
            st.stop()

        try:
            if action == "📩 Get IPP summary by email":
                chatbot.send_email_summary(collected, email)
                st.success(f"IPP summary sent to {email} 📩")

            else:
                # Convert date → datetime (fixed time slot)
                meeting_datetime = datetime.combine(
                    meeting_date,
                    datetime.strptime("15:00", "%H:%M").time()
                ).replace(tzinfo=pytz.timezone("Asia/Kolkata"))

                chatbot.schedule_meeting(
                    collected=collected,
                    email=email,
                    meeting_datetime=meeting_datetime
                )

                st.success("Meeting scheduled ✅ Check your email for the Google Meet link.")

            save_info("email_capture", True)
            st.rerun()

        except Exception as e:
            st.error(f"Action failed: {e}")