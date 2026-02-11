import os
import json
import litellm
from dotenv import load_dotenv

load_dotenv()


class IPPChatbot:
    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "openai/gpt-4.1-mini")

        # Screen-driven flow (matches Streamlit)
        self.sequence = [
            "company_domain",
            "product_focus",
            "mirroring_complete",
            "ipp_quick_build",
            "preview_output",
            "email_capture",
            "done"
        ]

    # --------------------------------
    # FLOW CONTROL
    # --------------------------------
    def get_current_step(self, collected: dict):
        for step in self.sequence:
            if step not in collected:
                return step
        return "done"

    # --------------------------------
    # STREAMLIT ADAPTER METHODS
    # --------------------------------
    def get_mirror_data(self, domain: str):
        return self.mirror_company(domain)

    def generate_preview(self, collected: dict):
        return self.build_preview(collected)

    def generate_email_summary(self, collected):
        return json.dumps(collected, indent=2)

    def send_email_summary(self, collected, email):
        print("Sending IPP summary to:", email)

    def schedule_meeting(self, collected, email, meeting_datetime):
        print("Meeting scheduled:", email, meeting_datetime)

    # --------------------------------
    # OFF CONTEXT DETECTION
    # --------------------------------
    def detect_off_context(self, user_input, step):
        prompt = f"""
Decide if user input is unrelated to the current onboarding step.

Step: {step}
Input: {user_input}

Return JSON:
{{"off_context": true/false}}
"""
        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(res.choices[0].message.content)["off_context"]

    # --------------------------------
    # ANSWER RANDOM QUESTIONS
    # --------------------------------
    def answer_off_context(self, user_input, collected):
        prompt = f"""
You are PIPE, a partner strategy assistant.

Context:
{json.dumps(collected, indent=2)}

User asked:
{user_input}

Answer briefly and return to onboarding.
"""
        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

    # --------------------------------
    # MIRROR PROGRAM
    # --------------------------------
    def mirror_company(self, domain):
        prompt = f"""
You are a Partner Program Analyst.

Analyze {domain}.

Return JSON:
program_type, motion, target_customer, region, buyer
"""
        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(res.choices[0].message.content)

    # --------------------------------
    # GPB via LLM
    # --------------------------------
    def calc_gpb(self, collected):
        prompt = f"""
Estimate Good Partner Benchmark (GPB).

INPUT:
{json.dumps(collected, indent=2)}

Return JSON:
target_annual_sourced_revenue_per_partner,
expected_activation_rate,
avg_deal_size,
time_to_first_deal,
result,
confidence
"""
        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(res.choices[0].message.content)

    # --------------------------------
    # TPP via LLM
    # --------------------------------
    def calc_tpp(self, collected):
        prompt = f"""
Estimate Target Partner Pool (TPP).

INPUT:
{json.dumps(collected, indent=2)}

Return JSON:
total_partners,
estimated_relevant_partners,
geo_split,
notes
"""
        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(res.choices[0].message.content)

    # --------------------------------
    # PREVIEW
    # --------------------------------
    def build_preview(self, collected):
        gpb = self.calc_gpb(collected)
        tpp = self.calc_tpp(collected)

        ipp = {
            "partner_types": collected.get("partner_types"),
            "geographic_focus": collected.get("geographic_focus"),
            "customer_focus": collected.get("customer_focus"),
            "industries": collected.get("industries"),
            "program_type": collected.get("partner_program_type"),
            "motion": collected.get("sales_motion"),
        }

        return {
            "ideal_partner_profile": ipp,
            "gpb_preview": gpb,
            "tpp_preview": tpp
        }
