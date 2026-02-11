# import os, json, re, litellm, streamlit as st
# from app.user_data import save_info, get_collected
# from app.knowledge_base import KNOWLEDGE_BASE

# class IPPChatbot:
#     def __init__(self):
#         self.model = os.getenv("MODEL_NAME", "gemini/gemini-1.5-flash")
        
#         # Define discovery sequence
#         self.identity_sequence = ["name", "email", "company_name"]
#         self.ipp_sequence = list(KNOWLEDGE_BASE["IPP_ATTRIBUTES"].keys())
#         self.gpb_sequence = list(KNOWLEDGE_BASE["GPB_ATTRIBUTES"].keys())
#         self.tpp_sequence = [k for k, v in KNOWLEDGE_BASE["TPP_ATTRIBUTES"].items() if not v.get("derived")]
#         self.full_sequence = self.identity_sequence + self.ipp_sequence + self.gpb_sequence + self.tpp_sequence

#     def process(self, user_input):
#         history = st.session_state.get("chat_history", [])
#         collected = get_collected()
        
#         remaining = [f for f in self.full_sequence if f not in collected]
#         if not remaining:
#             st.session_state.phase = "review"
#             return "Partner: ✅ Strategy complete!"
        
#         current_target = remaining[0]

#         # 1. EMAIL VALIDATION
#         if current_target == "email" and user_input.strip():
#             if not self._is_valid_email(user_input):
#                 return "Partner: That email is invalid. Please provide a valid email address."

#         # 2. PHYSICAL SECTOR FILTER (Prevents API questions for clothing brands)
#         if not self._is_field_relevant(current_target, collected):
#             save_info(current_target, "N/A - Physical Sector")
#             return self.process("") # Recursive jump

#         # 3. LOOP BREAKER (Prevents "Expertise" loop and KeyErrors)
#         if len(history) > 0:
#             last_entry = history[-1]
#             last_bot_msg = last_entry.get("content", last_entry.get("text", ""))
#             if user_input.strip().lower() in last_bot_msg.lower() and user_input.strip() != "":
#                  save_info(current_target, user_input.strip())
#                  return self.process("")

#         # 4. CLARIFICATION (1-2 lines max)
#         if self._is_clarification_request(user_input):
#             return f"Partner: {self._explain_concept(current_target, user_input)}"

#         # 5. EXTRACTION & SAVE
#         extracted = self._extract_data(user_input, history, current_target)
#         if current_target in extracted and extracted[current_target]:
#             save_info(current_target, extracted[current_target])
#         elif user_input.strip():
#             save_info(current_target, user_input.strip())

#         # MOVE TO NEXT
#         updated_collected = get_collected()
#         new_remaining = [f for f in self.full_sequence if f not in updated_collected]
#         if not new_remaining:
#             st.session_state.phase = "review"
#             return "Partner: ✅ All set! Ready to review?"

#         return self._generate_refined_question(new_remaining[0])

#     def _is_valid_email(self, email):
#         pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
#         return re.match(pattern, email.strip()) is not None

#     def _is_field_relevant(self, field, collected):
#         industry = str(collected.get("industry", "general")).lower()
#         expertise = str(collected.get("expertise", "general")).lower()
#         tech_fields = ["api_capability", "custom_coding", "devops_maturity", "tech_stack"]
#         physical_sectors = ["clothing", "manufacturing", "apparel", "textile", "fashion", "retail"]

#         if field in tech_fields:
#             if any(s in industry or s in expertise for s in physical_sectors):
#                 return False
#             prompt = f"User is in {industry}. Is '{field}' relevant for this business? ONLY YES/NO."
#             try:
#                 res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}], temperature=0.0)
#                 return "YES" in res.choices[0].message.content.upper()
#             except: return True 
#         return True

#     def _explain_concept(self, field, query):
#         """Provides easy, non-technical explanations in 1-2 lines."""
#         desc = self._get_field_desc(field)
#         # We tell the AI to speak to a beginner and avoid 'corporate' words
#         prompt = f"""
#         Explain '{desc}' in 1 or 2 very simple sentences. 
#         Use 'everyday language' that a high schooler would understand. 
#         Do not use words like 'alignment', 'attributes', or 'strategic'.
#         """
#         try:
#             res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}])
#             return res.choices[0].message.content.strip()
#         except: 
#             return f"This just means {desc.replace('_', ' ')}."

#     def _generate_refined_question(self, field):
#         """Asks questions in a friendly, easy-to-understand way."""
#         desc = self._get_field_desc(field)
#         if field == "name": return "Partner: Hi! What is your name?"
#         if field == "email": return "Partner: What's your email address?"
        
#         # We force the bot to avoid jargon in the questions too
#         prompt = f"Ask about '{desc}' using very simple, friendly words. Keep it under 10 words."
#         try:
#             res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}], temperature=0.1)
#             return f"Partner: {res.choices[0].message.content.strip()}"
#         except: 
#             return f"Partner: Tell me about your {field.replace('_', ' ')}."
#     def _extract_data(self, user_input, history, target):
#         prompt = f"Extract '{target}' from: '{user_input}'. Return ONLY JSON."
#         try:
#             res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, temperature=0.0)
#             return json.loads(res.choices[0].message.content)
#         except: return {}

#     def _is_clarification_request(self, text):
#         return any(w in text.lower() for w in ["what", "mean", "help", "explain", "why"]) or "?" in text

#     def _get_field_desc(self, field):
#         for cat in KNOWLEDGE_BASE:
#             if field in KNOWLEDGE_BASE[cat]: return KNOWLEDGE_BASE[cat][field]["description"]
#         return field.replace("_", " ")


import os, json, re, litellm, streamlit as st
from app.user_data import save_info, get_collected
from app.knowledge_base import KNOWLEDGE_BASE

class IPPChatbot:
    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "gemini/gemini-1.5-flash")
        self.identity_sequence = ["name", "email", "company_name"]
        self.ipp_sequence = list(KNOWLEDGE_BASE["IPP_ATTRIBUTES"].keys())
        self.gpb_sequence = list(KNOWLEDGE_BASE["GPB_ATTRIBUTES"].keys())
        self.tpp_sequence = [k for k, v in KNOWLEDGE_BASE["TPP_ATTRIBUTES"].items() if not v.get("derived")]
        self.full_sequence = self.identity_sequence + self.ipp_sequence + self.gpb_sequence + self.tpp_sequence

    def process(self, user_input):
        history = st.session_state.get("chat_history", [])
        collected = get_collected()
        remaining = [f for f in self.full_sequence if f not in collected]
        
        if not remaining:
            st.session_state.phase = "review"
            return "Partner: ✅ Strategy complete!"
        
        current_target = remaining[0]

        # 1. CLARIFICATION GATE (Stops skipping)
        if self._is_clarification_request(user_input):
            explanation = self._explain_concept(current_target, user_input)
            # We return the explanation but DON'T save any data, so the question repeats
            return f"{explanation}\n\nSo, with that in mind, what is your {current_target.replace('_', ' ')}?"

        # 2. EMAIL VALIDATION
        if current_target == "email" and user_input.strip():
            if not self._is_valid_email(user_input):
                return "Partner: That email is invalid. Please provide a valid email address."

        # 3. PHYSICAL SECTOR FILTER
        if not self._is_field_relevant(current_target, collected):
            save_info(current_target, "N/A - Physical Sector")
            return self.process("") 

        # 4. EXTRACTION & SAVE (Only if user didn't ask a question)
        extracted = self._extract_data(user_input, history, current_target)
        if current_target in extracted and extracted[current_target]:
            save_info(current_target, extracted[current_target])
        elif user_input.strip():
            save_info(current_target, user_input.strip())

        # MOVE TO NEXT
        updated_collected = get_collected()
        new_remaining = [f for f in self.full_sequence if f not in updated_collected]
        if not new_remaining:
            st.session_state.phase = "review"
            return "Partner: ✅ All set! Ready to review?"

        return self._generate_refined_question(new_remaining[0])

    def _is_valid_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email.strip()) is not None

    def _is_field_relevant(self, field, collected):
        # We search across all collected data for any physical business keywords
        all_vals = str(collected.values()).lower()
        tech_fields = ["api_capability", "custom_coding", "devops_maturity", "tech_stack"]
        # Aggressive keywords to catch manufacturing, steel, etc.
        physical_keywords = ["clothing", "manufacturing", "apparel", "textile", "steel", "iron", "industrial", "factory"]

        if field in tech_fields:
            if any(k in all_vals for k in physical_keywords):
                return False
        return True

    def _explain_concept(self, field, query):
        desc = self._get_field_desc(field)
        prompt = f"Explain '{desc}' simply in 1-2 lines for a non-tech person. Ask for their info."
        try:
            res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content.strip()
        except: return f"This means {desc.replace('_', ' ')}."

    def _generate_refined_question(self, field):
        """Asks short, personalized questions using collected data."""
        collected = get_collected()
        user_name = collected.get("name", "there")
        biz_name = collected.get("company_name", "your company")
        desc = self._get_field_desc(field)
        
        # Static starts for identity
        if field == "name": return "Hi! I'm your Partner AI assistant. What is your name?"
        if field == "email": return f"Nice to meet you, {user_name}! What's your email?"
        if field == "company_name": return f"Got it. And what is the name of your company?"

        # Dynamic strategy questions - 1 line, personalized
        prompt = f"""
        Ask {user_name} from {biz_name} about their '{desc}' in one short, friendly sentence.
        Use their name or company name. Keep it under 12 words.
        """
        try:
            res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}], temperature=0.7)
            return f"Partner: {res.choices[0].message.content.strip()}"
        except: 
            return f"Partner: {user_name}, can you tell me about the {desc} for {biz_name}?"

    def _extract_data(self, user_input, history, target):
        prompt = f"Extract '{target}' from: '{user_input}'. Return ONLY JSON."
        try:
            res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, temperature=0.0)
            return json.loads(res.choices[0].message.content)
        except: return {}

    def _is_clarification_request(self, text):
        return any(w in text.lower() for w in ["what", "mean", "help", "explain", "why"]) or "?" in text

    def _get_field_desc(self, field):
        for cat in KNOWLEDGE_BASE:
            if field in KNOWLEDGE_BASE[cat]: return KNOWLEDGE_BASE[cat][field]["description"]
        return field.replace("_", " ")