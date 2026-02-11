import os
import json
import litellm
from datetime import datetime
from dotenv import load_dotenv
from utils.email_utils import send_email
from utils.meet_utils import create_google_meet

load_dotenv()


class ChatIPPBot:
    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "openai/gpt-4.1-mini")

        # Ordered chat flow
        self.sequence = [
            "intro",
            "user_name",
            "company_domain",
            "product_focus",
            "mirroring",
            "mirror_confirm",
            "ipp_quick_build",
            "preview",
            "email_capture",
            "meeting_schedule"
        ]

    # ------------------------------------
    # Determine next step
    # ------------------------------------
    def get_next_step(self, collected: dict) -> str:
        for step in self.sequence:
            if step not in collected:
                return step
        return "complete"

    # ------------------------------------
    # Bot prompts
    # ------------------------------------
    def get_bot_prompt(self, step: str, collected: dict) -> str:
        prompts = {
            "intro": (
                "👋 Hi, I’m PIPE — your Partner Strategy Assistant.\n\n"
                "Let’s build your Ideal Partner Profile (IPP) in minutes.\n\n"
                "What’s your name?"
            ),

            "user_name": "Nice to meet you, {user_name}! What’s your company domain? (e.g. acme.com)",

            "company_domain": "Great. What product or solution do you want partners for?",

            "product_focus": "Perfect. Let me analyze your likely partner program setup…",

            "mirroring": (
                "🔍 Here’s what we found about your partner program:\n\n"
                "Program Type: {program_type}\n"
                "Motion: {motion}\n"
                "Target Customer: {target_customer}\n"
                "Region: {region}\n"
                "Buyer: {buyer}\n\n"
                "Type **confirm** or tell me what to change."
            ),

            "mirror_confirm": (
                "Awesome 👍 Now let’s define your Ideal Partner Profile.\n\n"
                "Tell me:\n"
                "• Partner types\n"
                "• Tech focus\n"
                "• Customer focus\n"
                "• Regions"
            ),

            "ipp_quick_build": "Great 🚀 Generating your IPP preview now…",

            "preview": "Here’s your IPP Preview. Would you like me to **Email** it to you or **Schedule** a walkthrough?",

            "email_capture": "Please enter your email address to send the summary.",

            "meeting_schedule": "What date should we schedule your 15-min walkthrough? (YYYY-MM-DD)"
        }

        text = prompts.get(step, "")

        try:
            return text.format(**collected)
        except:
            return text

    # ------------------------------------
    # MIRRORING
    # ------------------------------------
    def get_mirror_data(self, domain: str) -> dict:
        prompt = f"""
You are a Partner Program Analyst.

Analyze the company with website: {domain}

Infer the MOST LIKELY partner program characteristics.

Return ONLY valid JSON with keys:
- program_type
- motion
- target_customer
- region
- buyer
"""
        try:
            res = litellm.completion(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(res.choices[0].message.content)
        except Exception as e:
            print("⚠️ Mirror failed:", e)
            return {
                "program_type": "MSP",
                "motion": "Co-sell",
                "target_customer": "Mid-market",
                "region": "Global",
                "buyer": "IT Leaders"
            }

    # ------------------------------------
    # GPB
    # ------------------------------------
    def calculate_gpb_preview_llm(self, collected: dict) -> dict:
        prompt = f"""
You are a Partner Strategy Analyst.

Estimate a Good Partner Benchmark (GPB).

Context:
{json.dumps(collected, indent=2)}

Return ONLY valid JSON with keys:
- target_annual_sourced_revenue_per_partner
- expected_activation_rate
- avg_deal_size
- time_to_first_deal
- result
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
                "target_annual_sourced_revenue_per_partner": "$120,000",
                "expected_activation_rate": "30%",
                "avg_deal_size": "$25,000",
                "time_to_first_deal": "90 days",
                "result": "Your GPB target: $120,000 per partner annually"
            }

    # ------------------------------------
    # TPP
    # ------------------------------------
    def calculate_tpp_preview_llm(self, collected: dict) -> dict:
        prompt = f"""
You are a Partner Market Analyst.

Estimate the Target Partner Pool (TPP).

Context:
{json.dumps(collected, indent=2)}

Return ONLY valid JSON with keys:
- target_partner_pool
- rationale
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
                "target_partner_pool": "~120 partners",
                "rationale": "Based on SaaS coverage modeling."
            }

    # ------------------------------------
    # Generate Preview
    # ------------------------------------
    def generate_preview(self, collected: dict) -> dict:
        return {
            "gpb_preview": self.calculate_gpb_preview_llm(collected),
            "tpp_preview": self.calculate_tpp_preview_llm(collected)
        }

    # ------------------------------------
    # Email Summary
    # ------------------------------------
    def generate_email_summary(self, collected: dict) -> str:
        preview = self.generate_preview(collected)
        gpb = preview["gpb_preview"]
        tpp = preview["tpp_preview"]

        return f"""
Hi {collected.get('user_name','')},

Here’s your IPP Preview:

GPB:
Revenue / Partner: {gpb['target_annual_sourced_revenue_per_partner']}
Activation Rate: {gpb['expected_activation_rate']}
Deal Size: {gpb['avg_deal_size']}
Time to First Deal: {gpb['time_to_first_deal']}

TPP:
Target Pool: {tpp['target_partner_pool']}
Rationale: {tpp['rationale']}

— PIPE Team
""".strip()

    # ------------------------------------
    # Send Email
    # ------------------------------------
    def send_email_summary(self, collected: dict, recipient_email: str):
        body = self.generate_email_summary(collected)
        send_email(
            recipient=recipient_email,
            subject="Your PIPE IPP Preview",
            body=body
        )

    # ------------------------------------
    # Schedule Meeting
    # ------------------------------------
    def schedule_meeting(self, collected, email, meeting_date: datetime):
        meet_link = create_google_meet(email=email, meeting_date=meeting_date)

        body = f"""
Hi {collected.get('user_name','')},

Your PIPE walkthrough is booked 🎯

📅 {meeting_date.strftime("%A, %d %B %Y")}
🔗 {meet_link}

— PIPE Team
"""

        send_email(
            recipient=email,
            subject="PIPE Walkthrough – Meet Link",
            body=body
        )
