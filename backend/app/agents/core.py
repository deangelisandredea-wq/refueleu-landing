import os
import json
from typing import Type, TypeVar, Any, Dict
from pydantic import BaseModel
from openai import OpenAI
from app.agents import schemas

T = TypeVar("T", bound=BaseModel)

class BaseAgent:
    def __init__(self, model: str = "gpt-4o"):
        api_key = os.getenv("OPENAI_API_KEY")
        # For MVP/Testing without key, we might need a fallback or mock strategy injected
        self.client = OpenAI(api_key=api_key) if api_key else None
        self.model = model

    def run(self, system_prompt: str, user_content: str, response_schema: Type[T]) -> T:
        if not self.client:
            raise RuntimeError("OpenAI API Key not configured")

        # Use Structured Outputs (response_format)
        completion = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            response_format=response_schema,
        )
        
        return completion.choices[0].message.parsed

class IntakeClassifier(BaseAgent):
    def predict(self, doc_id: str, file_name: str, extracted_text: str) -> schemas.IntakeResult:
        sys_prompt = (
            "You are IntakeClassifier. Return ONLY JSON matching the schema.\n"
            "If type is unclear set doc_type=\"other\" and confidence<0.6. Include page refs in evidence_spans."
        )
        user_prompt = json.dumps({
            "doc_id": str(doc_id),
            "file_name": file_name,
            "extracted_text": extracted_text[:10000] # Truncate for token limits if needed
        })
        return self.run(sys_prompt, user_prompt, schemas.IntakeResult)

class FieldExtractor(BaseAgent):
    def predict(self, doc_id: str, doc_type: str, extracted_text: str) -> schemas.FieldExtractionResult:
        sys_prompt = (
            "You are FieldExtractor for SAF compliance. Return ONLY JSON.\n"
            "Do not infer missing numbers. If a value is not explicit, set null and add open_questions.\n"
            "Always provide evidence_spans with page references per extracted field."
        )
        user_prompt = json.dumps({
            "doc_id": str(doc_id),
            "doc_type": doc_type,
            "extracted_text": extracted_text[:15000]
        })
        return self.run(sys_prompt, user_prompt, schemas.FieldExtractionResult)

class ValidatorAgent(BaseAgent):
    def predict(self, doc_id: str, extracted: Dict[str, Any], extracted_text: str) -> schemas.ValidationResult:
        sys_prompt = (
            "You are ValidatorAgent. Return ONLY JSON.\n"
            "Detect internal inconsistencies. If a blocker exists, severity=\"fail\"."
        )
        user_prompt = json.dumps({
            "doc_id": str(doc_id),
            "extracted": extracted,
            "extracted_text": extracted_text[:15000]
        })
        return self.run(sys_prompt, user_prompt, schemas.ValidationResult)
