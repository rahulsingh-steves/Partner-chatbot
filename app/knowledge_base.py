KNOWLEDGE_BASE = {
    "IPP_ATTRIBUTES": {
        # --- Core Partner Identity ---
        "partner_type": {
            "description": (
                "The structural classification of the partner's business model. "
                "ISVs build software; SIs (System Integrators) provide labor to implement tech; "
                "MSPs (Managed Service Providers) run IT for clients; VARs resell with added value. "
                "This determines the contract type and the nature of the relationship."
            ),
            "required": True
        },
        "partner_headquarters_country": {
            "description": (
                "The legal and administrative home base of the partner. This is critical for "
                "understanding tax jurisdictions, legal compliance, and primary cultural alignment."
            ),
            "required": True
        },
        "operating_regions": {
            "description": (
                "Specific geographic markets (e.g., EMEA, AMER, APAC) where the partner has active sales "
                "teams and support staff. A partner may be HQ'd in the US but only operate in Western Europe."
            ),
            "required": False
        },

        # --- Business & Offering Model ---
        "offering_type": {
            "description": (
                "The core product or service the partner brings to market. For example, do they sell "
                "SaaS licenses, specialized AI hardware, or cybersecurity consulting? This ensures "
                "their portfolio complements our own."
            ),
            "required": True
        },
        "delivery_model": {
            "description": (
                "The methodology used to get solutions to customers. This could be 'White-labeled' "
                "(they sell it as their own), 'Co-sell' (we sell together), or 'Referral' (they just pass the lead)."
            ),
            "required": False
        },

        # --- Technical & Capability Fit ---
        "tech_focus": {
            "description": (
                "The specific technology domains where the partner has deep expertise. Examples include "
                "Cloud-Native architecture, GenAI, ERP systems, or Edge Computing. This defines their technical 'DNA'."
            ),
            "required": True
        },
        "integration_capability": {
            "description": (
                "A measure of their engineering strength. Can they build custom APIs, connectors, and "
                "middleware to link our product with a customer's existing tech stack?"
            ),
            "required": False
        },

        # --- Customer Alignment ---
        "ideal_customer_profile": {
            "description": (
                "The 'Golden Customer' for this partner. If their ideal customer is a Fortune 500 "
                "manufacturing firm and ours is a small fintech startup, the partnership may fail due to misalignment."
            ),
            "required": True
        },
        "customer_segment": {
            "description": (
                "The specific market tier they target. SMB (1-100 employees), Mid-Market (100-2000), "
                "or Enterprise (2000+). Different segments require different sales motions."
            ),
            "required": False
        },

        # --- Scale & Maturity ---
        "company_size_range": {
            "description": (
                "The partner's organizational scale, usually measured by employee count or annual "
                "revenue. Large partners offer scale but move slowly; small partners are agile but may lack resources."
            ),
            "required": False
        },
        "years_in_business": {
            "description": (
                "A proxy for stability and market reputation. New firms may be more innovative, "
                "while older firms have established customer trust."
            ),
            "required": False
        },

        # --- Constraints & Priorities ---
        "must_haves": {
            "description": (
                "Non-negotiable criteria. Examples: 'Must have ISO 27001 certification' or "
                "'Must be an existing Microsoft Gold Partner'."
            ),
            "required": True
        },
        "must_not_haves": {
            "description": (
                "Deal-breakers that immediately disqualify a partner. Common exclusions include "
                "competitive alliances, specific high-risk geographies, or lack of technical support staff."
            ),
            "required": True
        },
        "priority_attributes": {
            "description": (
                "The 'Weighted Values' of the partnership. Which of these attributes is the most "
                "important for this specific recruitment drive? (e.g., Regional coverage is #1)."
            ),
            "required": True
        },

        # --- Look-Alike Modeling ---
        "reference_partners": {
            "description": (
                "Names of existing partners who are already successful with us. This allows the AI "
                "to perform 'look-alike modeling' to find clones of your top performers."
            ),
            "required": True
        },
        "reference_partner_success_factors": {
            "description": (
                "The qualitative 'Why' behind successful partners. Do they win because of their "
                "close relationship with CEOs, or because of their specific industry specialized scripts?"
            ),
            "required": False
        }
    },

    "GPB_ATTRIBUTES": {
        "average_deal_size": {
            "description": (
                "The mean contract value (ACV) when this partner closes a customer. This is the "
                "foundation for calculating the ROI of the partnership."
            ),
            "required": True
        },
        "deal_size_range": {
            "description": (
                "The spread between their smallest and largest deals. Helps us understand if they "
                "are consistent or rely on 'whale' deals."
            ),
            "required": False
        },
        "customers_per_year": {
            "description": (
                "The expected sales velocity. How many new customer logos can this partner "
                "realistically bring in over a 12-month period?"
            ),
            "required": True
        }
    },

    "TPP_ATTRIBUTES": {
        "target_revenue_next_12_months": {
            "description": (
                "The total revenue goal you expect to generate specifically from NEW partners "
                "recruited during this cycle."
            ),
            "required": False
        },
        "partners_to_close": {
            "description": (
                "A calculated value: [Target Revenue] / ([Avg Deal Size] * [Customers Per Year]). "
                "Tells you exactly how many partners you need to sign."
            ),
            "derived": True
        },
        "target_partner_pool_size": {
            "description": (
                "The top-of-funnel requirement. Based on conversion rates (e.g., 10%), how many "
                "prospects must we identify to ensure we close the required number of partners?"
            ),
            "derived": True
        }
    }
}