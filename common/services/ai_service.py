from groq import Groq
from django.conf import settings
from django.core.cache import cache

client = None
if settings.GROQ_API_KEY:
    client = Groq(api_key=settings.GROQ_API_KEY)


def generate_api_description(api_name: str, endpoints: list) -> str | None:
    """Generate API description using AI."""
    if not client:
        return None
    
    cache_key = f"ai_desc_{api_name}"
    cached = cache.get(cache_key)
    if cached:
        return cached
    
    prompt = f"""Write a brief, professional description for an API called "{api_name}" 
    with these endpoints: {endpoints}. Keep it under 100 words."""
    
    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
        )
        text = response.choices[0].message.content.strip()
        cache.set(cache_key, text, 86400)  # Cache 24 hours
        return text
    except Exception as e:
        print(f"[AI ERROR] {e}")
        return None