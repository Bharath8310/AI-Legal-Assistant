import os
import json
import tempfile
from openai import AzureOpenAI
from dotenv import load_dotenv
from rag.retriever import LegalRetriever
from pypdf import PdfReader

load_dotenv()


class LegalBrain:

    def __init__(self):
        self.client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version="2024-12-01-preview"
        )
        self.deployment_name = "gptmodel-demo"

        # Local FAISS retriever
        self.retriever = LegalRetriever()

        # 🔹 Load decision rules
        rules_path = os.path.join("rag", "decision_rules.json")
        with open(rules_path, "r") as f:
            self.decision_rules = json.load(f)

    # =============================
    # DOCUMENT SUMMARIZATION
    # =============================
    def summarize_document(self, uploaded_file, persona):
        """Summarize uploaded legal document (PDF only)"""

        try:
            file_name = uploaded_file.name.lower()

            if file_name.endswith(".pdf"):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_file.getvalue())
                    temp_path = tmp.name

                reader = PdfReader(temp_path)

                full_text = ""
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"

            elif file_name.endswith((".jpg", ".jpeg", ".png")):
                return "⚠️ Image summarization (OCR) not implemented yet. Please upload PDF."

            else:
                return "❌ Unsupported file type."

            if not full_text.strip():
                return "❌ No readable text found in document."

            # Prevent Azure rate limit
            MAX_CHARS = 12000
            if len(full_text) > MAX_CHARS:
                full_text = full_text[:MAX_CHARS]

            persona_instruction = {
                "Citizen": "Explain simply for a layperson.",
                "Law Student": "Use legal terminology.",
                "Legal Advocate": "Focus on obligations, risks, enforceability."
            }

            prompt = f"""
You are Nyay AI, an Indian legal assistant.

Summarize this legal document.
Highlight:
- key obligations
- termination clauses
- risks
- important sections

{persona_instruction[persona]}

Document:
{full_text}
"""

            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You analyze Indian legal documents."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"❌ Error reading document: {str(e)}"

    # =============================
    # DECISION RULE MATCHING
    # =============================
    def _match_rule(self, query):
        """Return next steps if query matches a rule"""
        q = query.lower()

        for rule in self.decision_rules.values():
            if any(k in q for k in rule["keywords"]):
                return rule["next_steps"]

        return None

    # =============================
    # RAG QUESTION ANSWERING
    # =============================
    def ask(self, query, persona):

        results = self.retriever.search(query, k=3)

        context_blocks = []
        sources = []

        for r in results:
            context_blocks.append(r["text"])
            sources.append(f'{r["source"]} {r["section"]}')

        context_text = "\n\n".join(context_blocks)

        base_restriction = (
            "You are Nyay AI, a specialized assistant for Indian Law. "
            "Use the provided legal context when relevant. "
            "If the answer is not present in the context, you may rely on your general knowledge of Indian law. "
            "Always stay within Indian legal domain and cite sections when known."
        )

        persona_map = {
            "Citizen": (
                f"{base_restriction} "
                "Explain the legal concept in clear, simple everyday language. "
                "Avoid legal jargon where possible. "
                "If legal terms are necessary, briefly explain them. "
                "Focus on what the law means for a common person and their rights or duties. "
                "Use short paragraphs and practical understanding."
            ),

            "Law Student": (
                f"{base_restriction} "
                "Provide a structured academic explanation suitable for a law student. "
                "Include correct legal terminology, relevant sections, and doctrinal clarity. "
                "Explain the legal principle, its purpose, and how it operates in law. "
                "Maintain textbook-style clarity and conceptual accuracy."
            ),

            "Legal Advocate": (
                f"{base_restriction} "
                "Respond as a practicing Indian lawyer advising on legal interpretation. "
                "Focus on procedural aspects, applicability, enforcement, and practical implications. "
                "Mention relevant statutory provisions and how they are used in practice. "
                "Keep the tone professional, precise, and litigation-aware."
            )
        }

        user_prompt = f"""
Legal Context:
{context_text}

User Question:
{query}

Provide a clear legal explanation.
Cite relevant provisions when available.
"""

        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=[
                {"role": "system", "content": persona_map[persona]},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            stream=True
        )

        # Stream main answer
        for chunk in response:
            if chunk.choices:
                content = chunk.choices[0].delta.content
                if content:
                    yield content

        # 🔹 Append decision-support steps
        steps = self._match_rule(query)
        if steps:
            yield "\n\n### ✅ What you can do next:\n"
            for s in steps:
                yield f"- {s}\n"