import os
import json
import litellm
from dotenv import load_dotenv

load_dotenv()


class IPPChatbot:

    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "openai/gpt-4.1-mini")

        self.sequence = [
            "opening",
            "company_domain",
            "product_focus",
            "mirror",
            "ipp_build",
            "preview",
            "cta",
            "audit",
            "complete"
        ]

    # ---------------- FLOW ---------------- #
    def get_current_step(self, collected):
        for step in self.sequence:
            if step not in collected:
                return step
        return "complete"

    # ---------------- QUESTIONS ---------------- #
    def get_dynamic_question(self, step, collected):

        if step == "opening":
            return (
                "Hi! I'm your IPP Partner Strategy Assistant 🚀\n\n"
                "I’ll help you define your Ideal Partner Profile in just a few minutes.\n\n"
                "To start, what’s your company website or domain?"
            )

        if step == "company_domain":
            return "What product or solution do you want partners to sell or deliver?"

        if step == "product_focus":
            return "Great. Give me a moment while I analyze your partner motion…"

        if step == "ipp_build":
            return (
                "Now let’s define your Ideal Partner Profile.\n\n"
                "What partner types do you want to recruit? "
                "(MSP, SI, Agency, ISV, Reseller, etc.)"
            )

        if step == "cta":
            return (
                "Would you like your IPP summary emailed, "
                "or should we schedule a 15-min walkthrough?"
            )

        if step == "audit":
            return (
                "Optional: Paste 5–10 partner company names or domains "
                "for an informatics audit, or type `skip`."
            )

        return "Tell me a bit more."

    # ---------------- HANDLE INPUT ---------------- #
    def handle_user_input(self, collected, step, answer):

        if step == "mirror" and answer.lower() == "confirm":
            collected["mirror"] = collected.get("mirror")

        else:
            collected[step] = answer

        return collected

    # ---------------- MIRROR ---------------- #
    def generate_mirror(self, collected):

        domain = collected.get("opening")

        prompt = f"""
You are a Partner Program Analyst.
Analyze company: {domain}

Return JSON ONLY:
{{
  "partner_type": "",
  "motion": "",
  "customer": "",
  "region": "",
  "buyer": "",
  "state": ""
}}
"""

        try:
            res = litellm.completion(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(res.choices[0].message.content)
        except:
            return {
                "partner_type": "MSP / SI",
                "motion": "Co-sell",
                "customer": "Mid-market",
                "region": "Global",
                "buyer": "IT Leaders",
                "state": "Building partner program"
            }

    # ---------------- PREVIEW ---------------- #
    def generate_preview(self, collected):

        prompt = f"""
You are a Partner Strategy Consultant.

User data:
{json.dumps(collected, indent=2)}

Return JSON ONLY:
{{
  "ideal_partner_profile": {{
    "partner_types": [],
    "regions": [],
    "customer_segment": "",
    "industries": "",
    "motion": ""
  }},
  "gpb_preview": {{
    "revenue_per_partner": "",
    "activation_rate": "",
    "avg_deal_size": "",
    "time_to_first_deal": "",
    "result": ""
  }},
  "tpp_preview": {{
    "target_partner_pool": "",
    "note": ""
  }}
}}
"""

        res = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        return json.loads(res.choices[0].message.content)

    # ---------------- RENDER PREVIEW ---------------- #
    def render_preview(self, preview):

        ipp = preview["ideal_partner_profile"]
        gpb = preview["gpb_preview"]
        tpp = preview["tpp_preview"]

        return f"""
### ✅ Your IPP Preview

**Ideal Partner Profile**
• Partner Types: {", ".join(ipp["partner_types"])}
• Regions: {", ".join(ipp["regions"])}
• Customer Segment: {ipp["customer_segment"]}
• Industries: {ipp["industries"]}
• Motion: {ipp["motion"]}

**Good Partner Benchmark (GPB)**
• Revenue / Partner: {gpb["revenue_per_partner"]}
• Activation Rate: {gpb["activation_rate"]}
• Avg Deal Size: {gpb["avg_deal_size"]}
• Time to First Deal: {gpb["time_to_first_deal"]}
• Result: {gpb["result"]}

**Target Partner Pool (TPP)**
• Pool Size: {tpp["target_partner_pool"]}
• Note: {tpp["note"]}
"""

