from sentence_transformers import SentenceTransformer
from google import genai
import chromadb
import streamlit as st


class KnowledgeAgent:

    def __init__(self):

        # ==========================
        # Gemini
        # ==========================

        self.client_gemini = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        # ==========================
        # Chroma
        # ==========================

        self.client = chromadb.PersistentClient(
            path="vector_db"
        )

        self.collection = self.client.get_collection(
            name="steelmind_knowledge"
        )

        # ==========================
        # Embedding Model
        # ==========================

        self.embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    # =====================================
    # RETRIEVE DOCUMENTS
    # =====================================

    def retrieve_context(
        self,
        query,
        top_k=5
    ):

        query_embedding = (
            self.embedding_model
            .encode(query)
            .tolist()
        )

        results = self.collection.query(
            query_embeddings=[
                query_embedding
            ],
            n_results=top_k
        )

        return results

    # =====================================
    # BUILD CONTEXT
    # =====================================

    def build_context(
        self,
        results
    ):

        documents = results["documents"][0]
        metadata = results["metadatas"][0]

        context = []
        sources = []

        for doc, meta in zip(
            documents,
            metadata
        ):

            context.append(doc)

            sources.append(
                meta.get(
                    "source",
                    "Unknown Source"
                )
            )

        return (
            "\n\n".join(context),
            sorted(
                list(
                    set(sources)
                )
            )
        )

    # =====================================
    # GEMINI GENERATION
    # =====================================

    def generate_answer(
        self,
        question,
        context
    ):

        # =====================================
        # INTENT DETECTION
        # =====================================

        question_lower = question.lower()

        comparison_keywords = [
            "compare",
            "comparison",
            "difference",
            "versus",
            "vs",
            "better than",
            "which is better",
            "relative to"
        ]

        is_comparison = any(
            keyword in question_lower
            for keyword in comparison_keywords
        )

        # =====================================
        # RESPONSE FORMAT
        # =====================================

        if is_comparison:

            response_format = """
Return answer as a markdown table.

Format:

| Metric | Item A | Item B |
|---------|---------|---------|
| Frequency | ... | ... |
| Downtime | ... | ... |
| Repair Cost | ... | ... |
| Risk Profile | ... | ... |

Then provide:

## Conclusion

...

## Recommendation

...

Do not use long paragraphs.

The table is mandatory.
"""

        else:

            response_format = """
Return a professional industrial report.

Adapt the structure to the user's intent.

Examples:

Failure Analysis:
- Likely Failure
- Root Cause
- Supporting Evidence
- Recommended Actions
- Risk Level

Business Impact:
- Business Impact
- Financial Impact
- Operational Impact
- Recommendations

Troubleshooting:
- Symptoms
- Diagnosis Steps
- Corrective Actions

SOP Request:
- Procedure
- Safety Precautions
- Required Tools

Use markdown formatting.
"""

        # =====================================
        # GEMINI PROMPT
        # =====================================

        prompt = f"""
You are a Senior Reliability Engineer
working for a steel manufacturing company.

Question:

{question}

Retrieved Context:

{context}

Instructions:

1. Use ONLY the retrieved context.
2. Do not invent facts.
3. Do not copy chunks verbatim.
4. Convert retrieved information into professional engineering guidance.
5. Answer according to the user's intent.
6. Use concise, professional language.
7. Use markdown formatting.
8. Do not assume currency symbols.
9. Use values exactly as provided in the retrieved context.
{response_format}
"""

        # =====================================
        # GEMINI RESPONSE
        # =====================================

        response = (
            self.client_gemini
            .models
            .generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
        )

        return response.text

    # =====================================
    # COMPLETE QUESTION ANSWERING PIPELINE
    # =====================================

    def answer_question(
        self,
        question,
        top_k=5
    ):

        results = self.retrieve_context(
            query=question,
            top_k=top_k
        )

        context, sources = (
            self.build_context(
                results
            )
        )

        answer = (
            self.generate_answer(
                question=question,
                context=context
            )
        )

        return {

            "question": question,

            "answer": answer,

            "sources": sources,

            "context": context

        }


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    agent = KnowledgeAgent()

    result = agent.answer_question(
        "Bearing failure in motor with high vibration"
    )

    print("\n" + "=" * 60)
    print("KNOWLEDGE AGENT")
    print("=" * 60)

    print("\nQUESTION:")
    print(result["question"])

    print("\nANSWER:")
    print(result["answer"])

    print("\nSOURCES:")

    for source in result["sources"]:
        print(f"- {source}")