from utils import split_text

def generate_summary(transcript, llm):
    chunks = split_text(transcript, 500)

    partial_summaries = []

    for chunk in chunks:
        prompt = f"""
        Summarize the following text into clear bullet points.

        Return ONLY the summary.
        Do NOT include instructions or input text.

        Text:
        {chunk}
        """
        partial_summaries.append(llm(prompt))

    combined = "\n".join(partial_summaries)

    final_prompt = f"""
    Combine these into ONE clean, non-repetitive summary.

    Return ONLY the final summary.

    {combined}
    """

    return llm(final_prompt)


def generate_insights(text, llm):
    prompt = f"""
    Generate:

    - Key Insights
    - Applications
    - Advantages & Limitations

    Return ONLY the answer.

    Content:
    {text}
    """
    return llm(prompt)


def generate_article(summary, insights, llm):
    prompt = f"""
    Write a professional article with:

    - Title
    - Introduction
    - Key Points
    - Insights Section
    - Conclusion

    Return ONLY the article.

    Summary:
    {summary}

    Insights:
    {insights}
    """
    return llm(prompt)