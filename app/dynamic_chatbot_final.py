# dynamic_chatbot_final.py
import os
import json
import litellm
from dotenv import load_dotenv
from utils.email_utils import send_email
from utils.meet_utils import create_google_meet



load_dotenv()


class IPPChatbot:
    def __init__(self):
        self.model = os.getenv("MODEL_NAME", "openai/gpt-4.1-mini")
        print("OPENAI_API_KEY =", os.getenv("OPENAI_API_KEY"))

        # Canonical flow including email capture
        self.sequence = [
            "company_domain",
            "product_focus",
            "mirroring_complete",
            "ipp_quick_build",
            "preview_output",
            "email_capture"  # Screen 5
        ]

    # ------------------------------------
    # STEP TRACKING
    # ------------------------------------
    def get_current_step(self, collected: dict) -> str:
        for step in self.sequence:
            if step not in collected:
                return step
        return "complete"

    # ------------------------------------
    # SCREEN 2 — MIRRORING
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

Allowed values:
program_type: Referral, Reseller, MSP, SI / Consulting, Technology / ISV Alliances, Distributor-led
motion: Co-sell, Sell-through, Sell-with, Services-led, Marketplace
target_customer: SMB, Mid-market, Enterprise, Public sector
region: US/Canada, UK/EU, APAC, Global
buyer: short text
"""
        try:
            litellm.set_verbose = True
            res = litellm.completion(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(res.choices[0].message.content)
        except Exception as e:
            print("⚠️ LLM call failed, using default mirror data:", repr(e))
            return {
                "program_type": "MSP",
                "motion": "Co-sell",
                "target_customer": "Enterprise",
                "region": "Global",
                "buyer": "IT Leaders"
            }

    # ------------------------------------
    # GPB BASELINES
    # ------------------------------------
    GPB_BASELINES = {
        "SMB": {"avg_deal_size": 15000, "activation_rate": 0.25, "time_to_first_deal": 3},
        "Mid-market": {"avg_deal_size": 40000, "activation_rate": 0.30, "time_to_first_deal": 4},
        "Enterprise": {"avg_deal_size": 90000, "activation_rate": 0.20, "time_to_first_deal": 6},
    }

    # ------------------------------------
    # SCREEN 4 — GPB CALCULATION
    # ------------------------------------
        # ------------------------------------
    # SCREEN 4 — TPP via LLM
    # ------------------------------------
        # ------------------------------------
    # SCREEN 4 — TPP via LLM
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
- confidence

Target partner pool should be numeric + short explanation.
"""

        try:
            res = litellm.completion(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(res.choices[0].message.content)

        except Exception as e:
            print("⚠️ TPP LLM failed:", e)
            return {
                "target_partner_pool": "~120 partners",
                "rationale": "Fallback based on typical SaaS coverage.",
                "confidence": "Fallback estimate"
            }


    # def calculate_gpb_preview(self, collected: dict) -> dict:
    #     customer_focus = collected.get("customer_focus", "Mid-market + Enterprise").split(" + ")
    #     total_revenue = 0
    #     total_activation = 0
    #     total_deals = 0

    #     for segment in customer_focus:
    #         baseline = self.GPB_BASELINES.get(segment.strip(), self.GPB_BASELINES["Mid-market"])
    #         deals_per_partner = 4
    #         annual_revenue = baseline["avg_deal_size"] * deals_per_partner

    #         total_revenue += annual_revenue
    #         total_activation += baseline["activation_rate"]
    #         total_deals += deals_per_partner

    #     avg_activation_rate = int((total_activation / len(customer_focus)) * 100)
    #     avg_deal_size = int(total_revenue / total_deals) if total_deals else 0
    #     time_to_first_deal = max(
    #         [self.GPB_BASELINES.get(seg.strip(), {"time_to_first_deal": 4})["time_to_first_deal"]
    #          for seg in customer_focus]
    #     )

    #     return {
    #         "target_annual_sourced_revenue_per_partner": f"${total_revenue:,}",
    #         "expected_activation_rate": f"{avg_activation_rate}%",
    #         "avg_deal_size": f"${avg_deal_size:,}",
    #         "time_to_first_deal": f"{time_to_first_deal} months",
    #         "result": f"Your GPB target: ${total_revenue:,} per good partner per year",
    #         "confidence": "Preview estimate — finalized during PIPE analysis"
    #     }

    # ------------------------------------
    # SCREEN 4 — TPP ESTIMATE
    # ------------------------------------
        # ------------------------------------
    # SCREEN 4 — TPP via LLM
    # ------------------------------------
        # ------------------------------------
    # SCREEN 4 — GPB via LLM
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
- confidence

Use realistic SaaS partner assumptions.
Format money with $ and commas.
"""

        try:
            res = litellm.completion(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(res.choices[0].message.content)

        except Exception as e:
            print("⚠️ GPB LLM failed:", e)
            return {
                "target_annual_sourced_revenue_per_partner": "$120,000",
                "expected_activation_rate": "25%",
                "avg_deal_size": "$40,000",
                "time_to_first_deal": "4 months",
                "result": "Your GPB target: $120,000 per good partner per year",
                "confidence": "Fallback estimate"
            }


    # def calculate_tpp_preview(self, collected: dict) -> dict:
    #     regions_count = len(collected.get("geographic_focus", ["US", "UK"]))
    #     partner_types_count = len(collected.get("partner_types", ["MSP", "SI / Consulting"]))
    #     base_number = 10
    #     estimated_partners = regions_count * partner_types_count * base_number

    #     return {
    #         "target_partner_pool": f"~{estimated_partners} partners",
    #         "note": "Preview — validated against real market coverage in PIPE"
    #     }

    # ------------------------------------
    # SCREEN 4 — FULL PREVIEW
    # ------------------------------------
    def generate_preview(self, collected: dict) -> dict:
        gpb = self.calculate_gpb_preview_llm(collected)
        tpp = self.calculate_tpp_preview_llm(collected)

        return {
            "ideal_partner_profile": {
                "partner_types": collected.get("partner_types", ["MSP", "SI / Consulting"]),
                "regions": collected.get("geographic_focus", ["US", "UK"]),
                "customer_segment": collected.get("customer_focus", "Mid-market + Enterprise"),
                "industries": collected.get("industries", "Healthcare + Financial Services"),
                "motion": collected.get("sales_motion", "Co-sell / Services-led")
            },
            "gpb_preview": gpb,
            "tpp_preview": tpp
        }

    # ------------------------------------
    # SCREEN 5 — EMAIL SUMMARY
    # ------------------------------------
    def generate_email_summary(self, collected: dict) -> str:
        preview = self.generate_preview(collected)
        ipp = preview.get("ideal_partner_profile", {})
        gpb = preview.get("gpb_preview", {})
        tpp = preview.get("tpp_preview", {})

        email_text = f"""
Your Ideal Partner Profile (IPP) Preview:

Partner Types: {', '.join(ipp.get('partner_types', []))}
Regions: {', '.join(ipp.get('regions', []))}
Customer Segment: {ipp.get('customer_segment', '')}
Industries: {ipp.get('industries', '')}
Motion: {ipp.get('motion', '')}

Good Partner Benchmark (GPB):
Target annual sourced revenue per partner: {gpb.get('target_annual_sourced_revenue_per_partner', '$0')}
Expected activation rate: {gpb.get('expected_activation_rate', '0%')}
Average deal size: {gpb.get('avg_deal_size', '$0')}
Time-to-first-deal: {gpb.get('time_to_first_deal', '0 months')}
Result: {gpb.get('result', '')}

Target Partner Pool (TPP):
Estimated partners: {tpp.get('target_partner_pool', '~0')}
Note: {tpp.get('note', '')}

See your full preview in PIPE or schedule a 15-min walkthrough to get your TAM + real partner matches.
"""
        return email_text.strip()

    
    
    ###send emails 
    def send_email_summary(self, collected: dict, recipient_email: str):
        body = self.generate_email_summary(collected)
        subject = "Your IPP Preview + GPB/TPP Summary"
        send_email(recipient=recipient_email, subject=subject, body=body)
        
        
        
    ###schedule meeting invite
    def schedule_meeting(self, collected, email, meeting_date):
        meet_link = create_google_meet(
            email=email,
            meeting_date=meeting_date
        )

        body = f"""
Hi,

Your PIPE walkthrough is scheduled 🎯

📅 Date: {meeting_date.strftime("%A, %d %B %Y")}
⏰ Duration: 30 minutes
🔗 Google Meet: {meet_link}

We’ll walk through:
- Your IPP
- TAM sizing
- Example partner matches

See you soon!
— PIPE Team
"""

        send_email(
            recipient=email,
            subject="Your PIPE Walkthrough – Google Meet Link",
            body=body
        )