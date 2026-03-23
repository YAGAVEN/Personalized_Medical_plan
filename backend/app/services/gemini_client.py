"""
Gemini LLM Client
Google Gemini API integration for complex reasoning
"""
from typing import Optional, Dict, Any, List
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential
import asyncio
from app.core.config import settings
from app.core.logging import logger


class GeminiClient:
    """
    Client for Google Gemini API
    Used for complex medical reasoning tasks
    """
    
    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        self.timeout = settings.gemini_timeout
        self.model = None
        
        if self.api_key and self.api_key != "your_gemini_api_key_here":
            self._initialize()
    
    def _initialize(self):
        """Initialize Gemini client"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            logger.info(f"Gemini client initialized with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate completion from Gemini
        
        Args:
            prompt: User prompt
            system_instruction: Optional system instruction
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Max tokens to generate
            **kwargs: Additional generation parameters
            
        Returns:
            Response dictionary with 'response', 'model', 'tokens'
        """
        if not self.model:
            raise ValueError("Gemini client not initialized. Check API key.")
        
        try:
            # Configure generation
            generation_config = {
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 40,
            }
            
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            generation_config.update(kwargs)
            
            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    self.model_name,
                    system_instruction=system_instruction
                )
            else:
                model = self.model
            
            # Generate in thread pool (Gemini SDK is sync)
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
            )
            
            # Extract response
            text = response.text if hasattr(response, 'text') else ""
            
            # Token counting (approximate)
            tokens = len(text.split())
            
            return {
                "response": text,
                "model": self.model_name,
                "tokens": tokens,
                "finish_reason": response.candidates[0].finish_reason.name if response.candidates else "STOP"
            }
        
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Chat-style interaction with Gemini
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Response dictionary
        """
        if not self.model:
            raise ValueError("Gemini client not initialized. Check API key.")
        
        try:
            # Convert messages to Gemini format
            chat_history = []
            for msg in messages[:-1]:  # All except last
                role = "user" if msg["role"] in ["user", "system"] else "model"
                chat_history.append({
                    "role": role,
                    "parts": [msg["content"]]
                })
            
            # Start chat
            chat = self.model.start_chat(history=chat_history)
            
            # Send last message
            last_message = messages[-1]["content"]
            
            generation_config = {
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 40,
            }
            generation_config.update(kwargs)
            
            # Generate in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: chat.send_message(
                    last_message,
                    generation_config=generation_config
                )
            )
            
            text = response.text if hasattr(response, 'text') else ""
            tokens = len(text.split())
            
            return {
                "response": text,
                "model": self.model_name,
                "tokens": tokens,
                "role": "assistant"
            }
        
        except Exception as e:
            logger.error(f"Gemini chat error: {e}")
            raise
    
    async def check_health(self) -> bool:
        """
        Check if Gemini API is available
        
        Returns:
            True if healthy, False otherwise
        """
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return False
        
        try:
            # Try a simple generation
            response = await self.generate(
                "Hello",
                max_tokens=10
            )
            return bool(response.get("response"))
        except Exception as e:
            logger.warning(f"Gemini health check failed: {e}")
            return False


# Global Gemini client instance
_gemini_client: Optional[GeminiClient] = None


def get_gemini_client() -> GeminiClient:
    """Get or create global Gemini client instance"""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
