import os
from groq import Groq

LENGTH_MAP = {
    "Short (~300 words)": 300,
    "Medium (~600 words)": 600,
    "Long (~1000 words)": 1000,
}

STYLE_MAP = {
    "Informative Blog": "an engaging blog post with insights and real-world relevance",
    "Technical Deep-Dive": "a detailed technical article with clear explanations",
    "Beginner-Friendly": "a simple and easy-to-understand explanation using examples",
    "News Summary": "a concise, objective news-style summary",
}


def build_prompt(transcript, title, style, length):
    word_count = LENGTH_MAP.get(length, 600)
    style_desc = STYLE_MAP.get(style, STYLE_MAP["Informative Blog"])

    trimmed = transcript[:12000]

    return f"""
You are a professional content writer.

Convert the following content into a high-quality article.

TITLE: {title}

REQUIREMENTS:
- Style: {style_desc}
- Length: ~{word_count} words
- Use headings (##)
- Improve clarity and flow
- Remove repetition and filler

STRUCTURE:
1. Catchy Title
2. Introduction
3. 2–4 Sections
4. Conclusion

IMPORTANT:
- Do NOT mention transcript/video
- Do NOT repeat phrases

CONTENT:
{trimmed}

Write the article now:
"""


def generate_article(transcript, title, style, length):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "", "Missing GROQ_API_KEY"

    try:
        client = Groq(api_key=api_key)

        prompt = build_prompt(transcript, title, style, length)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2048,
        )

        return response.choices[0].message.content.strip(), None

    except Exception as e:
        return "", str(e)