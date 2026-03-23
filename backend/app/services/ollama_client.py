"""
Ollama LLM Client
Local model inference with Ollama
"""
from typing import Optional, Dict, Any, List
import httpx
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
from app.core.logging import logger


class OllamaClient:
    """
    Async client for Ollama local LLM inference
    """
    
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = settings.ollama_timeout
        self.max_retries = settings.max_retries
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate completion from Ollama
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            **kwargs: Additional generation parameters
            
        Returns:
            Response dictionary with 'response', 'model', 'tokens'
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                    }
                }
                
                if system_prompt:
                    payload["system"] = system_prompt
                
                if max_tokens:
                    payload["options"]["num_predict"] = max_tokens
                
                # Merge additional options
                payload["options"].update(kwargs)
                
                logger.debug(f"Ollama request to {self.base_url}/api/generate")
                
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                
                return {
                    "response": data.get("response", ""),
                    "model": data.get("model", self.model),
                    "tokens": data.get("eval_count", 0),
                    "done": data.get("done", True)
                }
        
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama HTTP error: {e}")
            raise
        except httpx.TimeoutException as e:
            logger.error(f"Ollama timeout: {e}")
            raise
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Chat-style interaction with Ollama
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Response dictionary
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                    }
                }
                
                payload["options"].update(kwargs)
                
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                message = data.get("message", {})
                
                return {
                    "response": message.get("content", ""),
                    "model": data.get("model", self.model),
                    "tokens": data.get("eval_count", 0),
                    "role": message.get("role", "assistant")
                }
        
        except Exception as e:
            logger.error(f"Ollama chat error: {e}")
            raise
    
    async def check_health(self) -> bool:
        """
        Check if Ollama service is available
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception as e:
            logger.warning(f"Ollama health check failed: {e}")
            return False
    
    async def list_models(self) -> List[str]:
        """
        List available models
        
        Returns:
            List of model names
        """
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                models = [model["name"] for model in data.get("models", [])]
                return models
        except Exception as e:
            logger.error(f"Failed to list Ollama models: {e}")
            return []


# Global Ollama client instance
_ollama_client: Optional[OllamaClient] = None


def get_ollama_client() -> OllamaClient:
    """Get or create global Ollama client instance"""
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient()
    return _ollama_client
