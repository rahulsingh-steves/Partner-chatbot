# import streamlit as st
# import json

# def initialize_session():
#     """Initializes all necessary session variables."""
#     if "collected" not in st.session_state:
#         st.session_state.collected = {}
#     if "phase" not in st.session_state:
#         st.session_state.phase = "identity"
#     if "chat_history" not in st.session_state:
#         st.session_state.chat_history = []

# # def save_info(key, value):
# #     """Saves data and ensures no 'null' strings are stored."""
# #     if value and str(value).lower() != "null":
# #         st.session_state.collected[key] = str(value).strip()





# def save_info(key, value):
#     """Saves a business attribute to the session state."""
#     if "collected" not in st.session_state:
#         st.session_state.collected = {}
#     st.session_state.collected[key] = str(value).strip()

# def get_collected():
#     """Retrieves all confirmed partner program attributes[cite: 175]."""
#     return st.session_state.get("collected", {})

# def reset_session():
#     st.session_state.clear()
#     initialize_session()
    
# def export_final_json(meeting_info):
#     """Bundles all captured partner data + meeting details into one file."""
#     collected = get_collected()
    
#     final_package = {
#         "metadata": {
#             "firm": "Lexuss",
#             "report_version": "1.0",
#             "export_date": "2026-01-14"
#         },
#         "partner_profile": collected,
#         "meeting_schedule": meeting_info
#     }
    
#     # Return as string for the download button
#     return json.dumps(final_package, indent=4)




















import streamlit as st

def save_info(key, value):
    if "collected" not in st.session_state:
        st.session_state.collected = {}
    st.session_state.collected[key] = value


def get_collected():
    if "collected" not in st.session_state:
        st.session_state.collected = {}
    return st.session_state.collected
