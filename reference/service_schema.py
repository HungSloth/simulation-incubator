"""
Service attribute schema definition.
This is the target output format for service-type businesses.
Parallel to schema.py (products) but with service-appropriate fields.
"""

SERVICE_SCHEMA = {
    "type": "object",
    "required": [
        "name",
        "tags",
        "staff",
        "infrastructure",
        "certifications",
        "attributes",
    ],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "description": "Canonical service name"},
        "tags": {
            "type": "array",
            "minItems": 3,
            "items": {"type": "string"},
            "description": "Hierarchical tags, e.g. ['Service', 'Financial', 'Lending']",
        },
        "staff": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["role", "headcount_base", "skill_level", "required"],
                "additionalProperties": False,
                "properties": {
                    "role": {"type": "string"},
                    "headcount_base": {
                        "type": "number",
                        "description": "Minimum staff needed to operate at base capacity",
                    },
                    "skill_level": {
                        "type": "string",
                        "enum": ["entry", "junior", "mid", "senior", "expert"],
                    },
                    "required": {"type": "boolean"},
                },
            },
            "description": "Staff roles needed to deliver the service",
        },
        "infrastructure": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "required"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "required": {"type": "boolean"},
                },
            },
            "description": "Facilities, systems, and physical infrastructure needed",
        },
        "certifications": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Licenses, certifications, and regulatory approvals required to operate",
        },
        "consumables": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "per", "quantity", "unit"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "per": {
                        "type": "string",
                        "description": "What the consumption rate is tied to, e.g. client, tick, project, session, delivery",
                    },
                    "quantity": {"type": "number"},
                    "unit": {"type": "string"},
                },
            },
            "description": "Materials consumed in service delivery (fuel, paper, medical supplies, etc.)",
        },
        "attributes": {
            "type": "object",
            "required": [
                "expertise_ceiling",
                "complexity",
                "scalability",
                "client_retention",
                "overhead_ratio",
                "base_capacity",
                "tag_attributes",
            ],
            "additionalProperties": False,
            "properties": {
                "expertise_ceiling": {
                    "type": "number",
                    "description": "Max achievable service quality 0-100, based on complexity",
                },
                "complexity": {
                    "type": "number",
                    "description": "Operational complexity 0-100",
                },
                "scalability": {
                    "type": "number",
                    "description": "How efficiently capacity grows with more staff/infrastructure 0-100. High = scales easily, low = hard to scale",
                },
                "client_retention": {
                    "type": "number",
                    "description": "Base client stickiness 0-100. High = recurring/subscription, low = one-off transactional",
                },
                "overhead_ratio": {
                    "type": "number",
                    "description": "Fixed costs as percentage of total costs 0-100. High = heavy fixed costs, low = mostly variable",
                },
                "base_capacity": {
                    "type": "number",
                    "description": "Clients or transactions serviceable per tick at minimum staffing",
                },
                "tag_attributes": {
                    "type": "object",
                    "description": "Tag-specific attributes, e.g. financial services get 'risk_assessment', 'regulatory_burden'. Values 0-100.",
                    "additionalProperties": {"type": "number"},
                },
            },
        },
    },
}

# Example of a well-formed service output
EXAMPLE_OUTPUT = {
    "name": "Small Business Lending",
    "tags": ["Service", "Financial", "Lending"],
    "staff": [
        {
            "role": "loan officer",
            "headcount_base": 3,
            "skill_level": "senior",
            "required": True,
        },
        {
            "role": "credit analyst",
            "headcount_base": 2,
            "skill_level": "mid",
            "required": True,
        },
        {
            "role": "compliance officer",
            "headcount_base": 1,
            "skill_level": "senior",
            "required": True,
        },
        {
            "role": "collections agent",
            "headcount_base": 2,
            "skill_level": "junior",
            "required": False,
        },
        {
            "role": "administrative assistant",
            "headcount_base": 1,
            "skill_level": "entry",
            "required": False,
        },
    ],
    "infrastructure": [
        {"name": "office space", "required": True},
        {"name": "banking software platform", "required": True},
        {"name": "credit scoring system", "required": True},
        {"name": "document management system", "required": False},
        {"name": "client meeting rooms", "required": False},
    ],
    "certifications": [
        "banking_license",
        "lending_authority",
        "consumer_protection_compliance",
        "anti_money_laundering",
    ],
    "consumables": [
        {"name": "paper", "per": "client", "quantity": 0.5, "unit": "kg"},
    ],
    "attributes": {
        "expertise_ceiling": 80,
        "complexity": 70,
        "scalability": 60,
        "client_retention": 75,
        "overhead_ratio": 65,
        "base_capacity": 15,
        "tag_attributes": {
            "risk_assessment": 85,
            "regulatory_burden": 80,
            "trust_dependency": 90,
            "capital_intensity": 95,
        },
    },
}
