"""
Gemini LLM Client
Google Gemini API integration for complex reasoning
"""
from typing import Optional, Dict, Any, List
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception
from google.api_core.exceptions import NotFound
import asyncio
from app.core.config import settings
from app.core.logging import logger


def _is_retryable_gemini_error(error: Exception) -> bool:
    """Retry only transient failures, not invalid model errors."""
    return not isinstance(error, NotFound)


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
        retry=retry_if_exception(_is_retryable_gemini_error),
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
            
            response = await self._generate_content(
                prompt=prompt,
                generation_config=generation_config,
                system_instruction=system_instruction,
            )
            
            text = self._extract_text(response)
            
            # Token counting (approximate)
            tokens = len(text.split())
            
            return {
                "response": text,
                "model": self.model_name,
                "tokens": tokens,
                "finish_reason": self._extract_finish_reason(response)
            }

        except NotFound as e:
            fallback_response = await self._try_model_fallback(
                prompt=prompt,
                generation_config=generation_config,
                system_instruction=system_instruction,
            )
            if fallback_response is not None:
                text = self._extract_text(fallback_response)
                tokens = len(text.split())
                return {
                    "response": text,
                    "model": self.model_name,
                    "tokens": tokens,
                    "finish_reason": self._extract_finish_reason(fallback_response)
                }
            logger.error(f"Gemini model not found: {e}")
            raise
        
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            raise

    async def _generate_content(
        self,
        prompt: str,
        generation_config: Dict[str, Any],
        system_instruction: Optional[str] = None,
    ) -> Any:
        """Run sync Gemini SDK generation in threadpool."""
        if system_instruction:
            model = genai.GenerativeModel(
                self.model_name,
                system_instruction=system_instruction
            )
        else:
            model = self.model

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: model.generate_content(
                prompt,
                generation_config=generation_config
            )
        )

    async def _try_model_fallback(
        self,
        prompt: str,
        generation_config: Dict[str, Any],
        system_instruction: Optional[str] = None,
    ) -> Optional[Any]:
        """Try alternate model names when configured model is unavailable."""
        candidates = [
            "gemini-1.5-pro",
            "gemini-1.5-pro-latest",
            "gemini-1.5-flash-latest",
            "gemini-2.0-flash",
            "gemini-2.5-flash",
        ]

        for candidate in candidates:
            if candidate == self.model_name:
                continue
            try:
                logger.warning(f"Trying Gemini fallback model: {candidate}")
                if system_instruction:
                    candidate_model = genai.GenerativeModel(
                        candidate,
                        system_instruction=system_instruction
                    )
                else:
                    candidate_model = genai.GenerativeModel(candidate)

                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: candidate_model.generate_content(
                        prompt,
                        generation_config=generation_config
                    )
                )

                # Persist successful model for future requests.
                self.model_name = candidate
                self.model = genai.GenerativeModel(candidate)
                logger.info(f"Switched Gemini model to working fallback: {candidate}")
                return response

            except NotFound:
                continue
            except Exception as e:
                logger.warning(f"Gemini fallback model {candidate} failed: {e}")

        return None

    def _extract_text(self, response: Any) -> str:
        """Extract text safely from Gemini responses with multipart content."""
        texts: List[str] = []

        candidates = getattr(response, "candidates", None) or []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            parts = getattr(content, "parts", None) or []
            for part in parts:
                text = getattr(part, "text", None)
                if text:
                    texts.append(text)

        if texts:
            return "\n".join(texts).strip()

        return ""

    def _extract_finish_reason(self, response: Any) -> str:
        """Return finish reason if present, else a sensible default."""
        candidates = getattr(response, "candidates", None) or []
        if not candidates:
            return "STOP"

        finish_reason = getattr(candidates[0], "finish_reason", None)
        if finish_reason is None:
            return "STOP"

        name = getattr(finish_reason, "name", None)
        return name or str(finish_reason)
    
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
            
            text = self._extract_text(response)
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
