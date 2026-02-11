import os, json, re, litellm, streamlit as st
from app.user_data import save_info, get_collected
from app.knowledge_base import KNOWLEDGE_BASE

class IPPChatbot:
    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "openai/gpt-4.1-nano")
        
        # Updated sequence including the Informatics Audit at the end
        self.identity_sequence = ["name", "email", "company_domain", "product_focus"]
        self.mirror_sequence = ["program_type", "target_customer_segment", "target_region"]
        self.ipp_sequence = ["partner_types_recruit", "tech_expertise_needed"]
        self.audit_sequence = ["informatics_domains"] # Screen 6: Optional Audit
        
        self.full_sequence = self.identity_sequence + self.mirror_sequence + self.ipp_sequence + self.audit_sequence

    def process(self, user_input):
        history = st.session_state.get("chat_history", [])
        collected = get_collected()
        remaining = [f for f in self.full_sequence if f not in collected]
        
        if not remaining:
            st.session_state.phase = "review"
            return "✅ Your IPP Preview is ready! Check the results below."# [cite: 135]
        
        current_target = remaining[0]

        # --- MIRRORING LOGIC: "What We Found" [cite: 82-84] ---
        if current_target == "program_type" and "company_domain" in collected:
            # Placeholder for AI/Enrichment that "Mirrors" their program [cite: 173-175]
            mirror_msg = f"Based on {collected['company_domain']}, your program looks like an MSP/SI motion. Is that correct?" #[cite: 12]
            # If user says yes, we save and jump to next
            if "yes" in user_input.lower() or not user_input:
                save_info("program_type", "MSP/SI")
                return self.process("") 

        # --- CLARIFICATION GATE (1-2 lines max) ---
        if self._is_clarification_request(user_input):
            explanation = self._explain_concept(current_target, user_input)
            return f"{explanation}\n\nSo, what is your {current_target.replace('_', ' ')}?"

        # --- EXTRACTION & SAVE ---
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
            return "✅ All set! I've generated your Partner Strategy Preview." # [cite: 76]

        return self._generate_refined_question(new_remaining[0])

    def _generate_refined_question(self, field):
        collected = get_collected()
        user_name = collected.get("name", "there")
        
        questions = {
            "name": "Hi! I'm your Partner AI assistant. What is your name?",
            "email": f"Nice to meet you, {user_name}! What's your email?",
            "company_domain": "What is your company website (e.g., acme.com)?",
            "product_focus": "Which product are you recruiting partners for?",
            "target_customer_segment": "Do you focus on SMB, Mid-Market, or Enterprise?",
            "target_region": "Which regions do you operate in (US, UK, Global)?",
            "partner_types_recruit": "Which partner types (MSPs, SIs) do you need?",
            "tech_expertise_needed": "What tech expertise should they have?",
            "informatics_domains": "Optional: Paste 5-10 partner domains to audit for your demo."
        }
        
        question_text = questions.get(field, f"Tell me more about your {field}?")
        return f"Partner: {question_text}"
    
    def _explain_concept(self, field, query):
        desc = self._get_field_desc(field)
        prompt = f"Explain '{desc}' simply in 1-2 lines for a non-tech person. Ask for their info."
        try:
            res = litellm.completion(model=self.model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content.strip()
        except: return f"This means {desc.replace('_', ' ')}."
    
    # ... include your existing _extract_data and _is_clarification_request methods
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