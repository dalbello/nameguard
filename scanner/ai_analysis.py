import json
import os
from openai import OpenAI


def analyze_business_name(business_name: str) -> dict:
    client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

    prompt = f"""You are an expert business name risk analyst. Analyze the business name "{business_name}" and provide a comprehensive risk assessment.

Return a JSON object with EXACTLY this structure (no markdown, no code blocks, just raw JSON):
{{
    "brand_risk_score": <integer 0-100, where 0=no risk, 100=extreme risk>,
    "trademark_risk": {{
        "score": <integer 0-100>,
        "risk_level": "<Low|Medium|High|Critical>",
        "existing_trademarks": ["<list of similar existing trademarks/brands>"],
        "analysis": "<detailed trademark risk explanation>"
    }},
    "domain_availability": {{
        "score": <integer 0-100, higher=more likely taken>,
        "com_likely_available": <true|false>,
        "suggested_domains": ["<list of 5 alternative domain suggestions>"],
        "analysis": "<domain availability assessment>"
    }},
    "social_handles": {{
        "score": <integer 0-100, higher=more likely taken>,
        "platforms_checked": ["Twitter/X", "Instagram", "TikTok", "LinkedIn", "Facebook"],
        "likely_available": ["<platforms where handle is likely available>"],
        "likely_taken": ["<platforms where handle is likely taken>"],
        "analysis": "<social handle availability assessment>"
    }},
    "seo_collision": {{
        "score": <integer 0-100, higher=more collision>,
        "competing_terms": ["<existing brands/terms that would compete in search>"],
        "search_difficulty": "<Easy|Moderate|Hard|Very Hard>",
        "analysis": "<SEO collision and searchability assessment>"
    }},
    "summary": "<3-4 sentence executive summary of the overall brand risk>",
    "recommendations": ["<list of 3-5 actionable recommendations>"]
}}

Be thorough and realistic. Consider real-world brands, common terms, and industry knowledge."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a business name risk analyst. Always respond with valid JSON only, no markdown formatting."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=2000,
    )

    content = response.choices[0].message.content.strip()
    # Strip markdown code blocks if present
    if content.startswith('```'):
        content = content.split('\n', 1)[1]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()

    return json.loads(content)
