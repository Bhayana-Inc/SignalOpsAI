import anthropic
import openai
from typing import List, Dict, Optional
from config import settings
import logging
import json

logger = logging.getLogger(__name__)

class LLMClient:
    """Unified client for LLM providers (Anthropic Claude and OpenAI)"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL
        
        if self.provider == "anthropic":
            if not settings.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY not set")
            self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        elif self.provider == "openai":
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set")
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> Dict:
        """Generate response from LLM"""
        
        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        max_tok = max_tokens if max_tokens is not None else settings.LLM_MAX_TOKENS
        
        try:
            if self.provider == "anthropic":
                messages = [{"role": "user", "content": prompt}]
                
                kwargs = {
                    "model": self.model,
                    "max_tokens": max_tok,
                    "temperature": temp,
                    "messages": messages
                }
                
                if system_prompt:
                    kwargs["system"] = system_prompt
                
                response = self.client.messages.create(**kwargs)
                
                content = response.content[0].text
                
                # Try to parse JSON if requested
                if json_mode:
                    try:
                        content = json.loads(content)
                    except json.JSONDecodeError:
                        logger.warning("Failed to parse JSON response, returning raw text")
                
                return {
                    "text": content,
                    "metadata": {
                        "model": self.model,
                        "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                        "finish_reason": response.stop_reason
                    }
                }
            
            elif self.provider == "openai":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                kwargs = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temp,
                    "max_tokens": max_tok
                }
                
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}
                
                response = self.client.chat.completions.create(**kwargs)
                
                content = response.choices[0].message.content
                
                if json_mode:
                    try:
                        content = json.loads(content)
                    except json.JSONDecodeError:
                        logger.warning("Failed to parse JSON response, returning raw text")
                
                return {
                    "text": content,
                    "metadata": {
                        "model": self.model,
                        "tokens_used": response.usage.total_tokens,
                        "finish_reason": response.choices[0].finish_reason
                    }
                }
        
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            raise
    
    async def generate_with_context(
        self,
        query: str,
        context_docs: List[Dict],
        system_prompt: str,
        temperature: Optional[float] = None,
        json_mode: bool = False
    ) -> Dict:
        """Generate response with retrieved context documents"""
        
        # Build context string from documents
        context_str = "\n\n".join([
            f"[Source {i+1} - {doc['source_type']}]:\n{doc['content']}"
            for i, doc in enumerate(context_docs)
        ])
        
        # Build the full prompt
        full_prompt = f"""Context Documents:
{context_str}

User Query: {query}

Please provide a response based on the above context documents. Always cite your sources."""
        
        return await self.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            json_mode=json_mode
        )

# Global LLM client instance
llm_client = LLMClient()
