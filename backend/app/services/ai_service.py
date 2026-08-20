import os

from dotenv import load_dotenv
from mistralai.client import Mistral

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

if not MISTRAL_API_KEY:
    raise RuntimeError("MISTRAL_API_KEY is not configured")


client = Mistral(
    api_key=MISTRAL_API_KEY
)

def answer_question(document_text: str, question: str) -> str:

    prompt = f"""
You are an AI document assistant.

Answer the user's question using ONLY the information
contained in the document.

Do not invent information or use outside knowledge.

DOCUMENT:
--------------------
{document_text}
--------------------

QUESTION:
{question}

If the answer cannot be found in the document, respond:
"I could not find this information in the document."

Give a clear and concise answer.
"""

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    if not response.choices:
        raise RuntimeError("Mistral returned an empty response.")

    answer = response.choices[0].message.content

    if not answer:
        raise RuntimeError("Mistral returned an empty answer.")

    return answer.strip()