from dotenv import load_dotenv, find_dotenv
import os
from groq import Groq
from typing import Optional
import asyncio
from learning_app.models import Question
from asgiref.sync import sync_to_async

class LLM:
    def __init__(self, logger: object, token: Optional[str] = None):
        self.logger = logger 
        self._load_env('.env')
        self.LLM_TOKEN = token if token else os.getenv('LLM_TOKEN')
        
    def _load_env(self, target: str) -> None:
        try:
            base_dir = os.path.dirname(__file__)
            env_path = os.path.join(base_dir, target)
            env_file = find_dotenv(env_path)
            env_loaded = load_dotenv(env_file)

            if not env_loaded:
                self.logger.critical(".env file not loaded.")
                return None

            self.logger.debug(f".env file loaded from {env_file}")
            
        except Exception as e:
            self.logger.error(f"Failed to load .env file - {e}")
            return None
    
    def format_prompt(self, question: str) -> str:
        return (
            "Answer this in a simple, friendly, and clear way:\n\n"
            f"{question}\n"
        )

    def _sync_llm_call(self, question: str, model: str) -> str:
        
        client = Groq(api_key=self.LLM_TOKEN)
        prompt = self.format_prompt(question)
            
        try:
            response = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model,
            )
            answer = response.choices[0].message.content.strip()
            total_tokens = response.usage.total_tokens
            self.logger.debug(f"LLM response: {answer}")
            self.logger.debug(f"Used {total_tokens} total tokens.")
            return answer

        except Exception as e:
            self.logger.error(f"Unexpected error while asking model '{model}' - {e}")
            return None
    
    async def llm(self, question: Question) -> Question:
        
        model: str = 'llama-3.3-70b-versatile'
        loop = asyncio.get_running_loop()
        
        message = question.description if question.description else question.title
        answer = await loop.run_in_executor(None, self._sync_llm_call, message, model)
        if not answer:
            self.logger.error("LLM returned empty or failed. Skipping save.")
            return
        
        question.answer = answer
        await sync_to_async(question.save)()
        return question
    