# backend/ai/engine.py
import os
from core.config import MODELS_DIR
from ai.prompts import SYSTEM_PROMPT, build_context_prompt
from ai.context import get_case_summary

class AIEngine:
    def __init__(self):
        self.llm = None
        self.model_path = MODELS_DIR / "qwen2.5-1.5b-q4.gguf"

    def is_model_available(self) -> bool:
        return self.model_path.exists()

    def load_model(self):
        if self.llm is not None:
            return
        if not self.is_model_available():
            raise FileNotFoundError(f"Модель не найдена: {self.model_path}")
        from llama_cpp import Llama
        print("[*] Загрузка локальной ИИ-модели...")
        self.llm = Llama(
            model_path=str(self.model_path),
            n_ctx=4096,
            n_threads=8,
            n_batch=512,
            verbose=False
        )
        print("[+] ИИ-модель успешно загружена в память.")

    def generate_response(self, case, user_question: str, stream: bool = False):
        self.load_model()
        summary = get_case_summary(case, question=user_question)
        prompt = build_context_prompt(summary, user_question)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]

        response = self.llm.create_chat_completion(
            messages=messages,
            max_tokens=2048,
            temperature=0.1,
            stream=stream
        )

        if stream:
            for chunk in response:
                delta = chunk['choices'][0]['delta']
                if 'content' in delta:
                    yield delta['content']
        else:
            return response['choices'][0]['message']['content']