"""
Product attribute schema definition.
This is the target output format that our fine-tuned model will learn to produce.
"""

PRODUCT_SCHEMA = {
    "type": "object",
    "required": ["name", "tags", "raw_materials", "labor", "equipment", "compliance", "attributes"],
    "properties": {
        "name": {
            "type": "string",
            "description": "Canonical product name"
        },
        "tags": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Hierarchical tags, e.g. ['Product', 'Clothing', 'Footwear']"
        },
        "raw_materials": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "quantity_per_unit": {"type": "number"},
                    "unit": {"type": "string"},
                },
            },
            "description": "Materials needed to produce one unit"
        },
        "labor": {
            "type": "object",
            "properties": {
                "hours_per_unit": {"type": "number"},
                "skill_level": {
                    "type": "string",
                    "enum": ["unskilled", "semi-skilled", "skilled", "specialist", "expert"]
                },
                "specializations": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Required worker specializations, e.g. ['seamstress', 'leather worker']"
                }
            }
        },
        "equipment": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "required": {"type": "boolean"},
                }
            },
            "description": "Manufacturing equipment needed"
        },
        "compliance": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Regulatory/compliance categories, e.g. ['consumer_safety', 'environmental']"
        },
        "attributes": {
            "type": "object",
            "properties": {
                "quality_ceiling": {
                    "type": "number",
                    "description": "Max achievable quality 0-100, based on product complexity"
                },
                "complexity": {
                    "type": "number",
                    "description": "Manufacturing complexity 0-100"
                },
                "durability_base": {
                    "type": "number",
                    "description": "Base durability 0-100 before quality modifiers"
                },
                "tag_attributes": {
                    "type": "object",
                    "description": "Tag-specific attributes, e.g. footwear gets 'comfort', 'style', etc. Values 0-100."
                }
            }
        }
    }
}

# Example of a well-formed output — used in the prompt as a reference
EXAMPLE_OUTPUT = {
    "name": "Leather Work Boots",
    "tags": ["Product", "Clothing", "Footwear", "Workwear"],
    "raw_materials": [
        {"name": "leather", "quantity_per_unit": 1.2, "unit": "sq_meters"},
        {"name": "rubber", "quantity_per_unit": 0.4, "unit": "kg"},
        {"name": "steel", "quantity_per_unit": 0.1, "unit": "kg"},
        {"name": "adhesive", "quantity_per_unit": 0.05, "unit": "liters"},
        {"name": "thread", "quantity_per_unit": 15, "unit": "meters"},
        {"name": "eyelets", "quantity_per_unit": 12, "unit": "pieces"},
    ],
    "labor": {
        "hours_per_unit": 3.5,
        "skill_level": "skilled",
        "specializations": ["leather worker", "cobbler"]
    },
    "equipment": [
        {"name": "industrial sewing machine", "required": True},
        {"name": "leather cutting press", "required": True},
        {"name": "sole molding press", "required": True},
        {"name": "lasting machine", "required": False},
    ],
    "compliance": ["consumer_safety", "workplace_ppe_certification"],
    "attributes": {
        "quality_ceiling": 85,
        "complexity": 55,
        "durability_base": 80,
        "tag_attributes": {
            "comfort": 60,
            "style": 40,
            "weather_resistance": 75,
            "safety_rating": 70,
        }
    }
}
