from typing import List, Optional

def build_prompt(retrieved: List[str], user_question: str) -> str:
    ctx = "\n\n".join([f"FAQ {i+1}: {doc}" for i, doc in enumerate(retrieved)])

    prompt = f"""
        You are a helpful assistant. Use the provided FAQ context to answer the user's question.
        If the answer is not contained in the context, say you don't have that information
        and suggest contacting customer support.

        CONTEXT:
        {ctx}

        USER QUESTION: {user_question}

        Answer concisely in 2-5 sentences and, if possible, mention which FAQ(s) you used.
    """
    return prompt.strip()