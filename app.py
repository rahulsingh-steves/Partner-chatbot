import streamlit as st
from app.dynamic_chatbot_final import IPPChatbot
from app.user_data import get_collected, save_info

# -------------------------
# Initialize session
# -------------------------
if "chatbot" not in st.session_state:
    st.session_state.chatbot = IPPChatbot()

if "ai_mirror" not in st.session_state:
    st.session_state.ai_mirror = None

if "preview_data" not in st.session_state:
    st.session_state.preview_data = None

collected = get_collected()

# -------------------------
# Progress indicator
# -------------------------
progress_val = 0.1
if "company_domain" in collected:
    progress_val = 0.3
if "mirroring_complete" in collected:
    progress_val = 0.6
if "ipp_quick_build" in collected:
    progress_val = 0.9
st.progress(progress_val, text="~1 min left")

# -------------------------
# SCREEN 1: QUICK START
# -------------------------
if "company_domain" not in collected:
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

# -------------------------
# SCREEN 2: AI MIRRORING
# -------------------------
elif "mirroring_complete" not in collected:
    st.header("Here’s what we understand about your partner program")

    if st.session_state.ai_mirror is None:
        with st.spinner("Analyzing your partner ecosystem..."):
            st.session_state.ai_mirror = st.session_state.chatbot.get_mirror_data(collected["company_domain"])

    m = st.session_state.ai_mirror

    PROGRAM_TYPES = ["Referral", "Reseller", "MSP", "SI / Consulting", "Technology / ISV Alliances", "Distributor-led"]
    MOTIONS = ["Co-sell", "Sell-through", "Sell-with", "Services-led", "Marketplace"]
    TARGETS = ["SMB", "Mid-market", "Enterprise", "Public sector"]
    REGIONS = ["US/Canada", "UK/EU", "APAC", "Global"]

    col1, col2 = st.columns(2)
    with col1:
        program_type = st.selectbox("Partner program type", PROGRAM_TYPES, index=PROGRAM_TYPES.index(m.get("program_type", "MSP")) if m.get("program_type") in PROGRAM_TYPES else 0)
        motion = st.selectbox("Primary sales motion", MOTIONS, index=MOTIONS.index(m.get("motion", "Co-sell")) if m.get("motion") in MOTIONS else 0)
    with col2:
        target_customer = st.selectbox("Target customer", TARGETS, index=TARGETS.index(m.get("target_customer", "Mid-market")) if m.get("target_customer") in TARGETS else 1)
        region = st.selectbox("Primary region", REGIONS, index=REGIONS.index(m.get("region", "Global")) if m.get("region") in REGIONS else 3)
    buyer = st.text_input("Primary buyer / use case", value=m.get("buyer", "IT Leaders"))

    if st.button("Looks right – continue"):
        save_info("partner_program_type", program_type)
        save_info("sales_motion", motion)
        save_info("target_customer", target_customer)
        save_info("region", region)
        save_info("buyer", buyer)
        save_info("mirroring_complete", True)
        st.rerun()

# -------------------------
# SCREEN 3: IPP QUICK BUILD
# -------------------------
elif "ipp_quick_build" not in collected:
    st.header("Define your Ideal Partner Profile")
    st.subheader("This helps us identify the right partner types and size of your target pool")

    with st.form("screen_3"):
        partner_types = st.multiselect("Partner type(s) you want to recruit", ["MSPs", "SIs", "Resellers", "ISVs"], default=["MSPs", "SIs"])
        tech_focus = st.text_input("Technology focus and expertise they should have")
        other_products = st.text_input("Other products in their tech stack")
        customer_focus = st.selectbox("Their customer focus", ["SMB", "Mid-market", "Enterprise"], index=1)
        geographic_focus = st.multiselect("Geographic requirements", ["US", "UK", "APAC", "Global"], default=["US", "UK"])
        industries = st.multiselect("Industries", ["Healthcare", "Financial Services", "Retail", "Manufacturing"], default=["Healthcare", "Financial Services"])

        submitted = st.form_submit_button("Continue")
        if submitted:
            save_info("partner_types", partner_types)
            save_info("tech_focus", tech_focus)
            save_info("other_products", other_products)
            save_info("customer_focus", customer_focus)
            save_info("geographic_focus", geographic_focus)
            save_info("industries", industries)
            save_info("ipp_quick_build", True)
            st.rerun()

# -------------------------
# SCREEN 4: INSTANT PREVIEW OUTPUT
# -------------------------
elif "preview_output" not in collected:
    st.header("Your IPP Preview is Ready")
    st.subheader("Here’s what we’ll use when we run your preliminary PIPE search")

    if st.session_state.preview_data is None:
        st.session_state.preview_data = st.session_state.chatbot.generate_preview(collected)

    preview = st.session_state.preview_data

    st.markdown("### Ideal Partner Profile Summary")
    for k, v in preview["ideal_partner_profile"].items():
        st.write(f"**{k}:** {v}")

    st.markdown("### Good Partner Benchmark (GPB) - Quick Estimate")
    for k, v in preview["good_partner_benchmark"].items():
        st.write(f"**{k}:** {v}")

    st.markdown("### Target Partner Pool (TPP) - Preview")
    for k, v in preview["target_partner_profile"].items():
        st.write(f"**{k}:** {v}")

    if st.button("Finish Demo"):
        save_info("preview_output", True)
        st.success("IPP Preview completed!")
