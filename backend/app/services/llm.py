"""Gemini LLM service with structured Pydantic outputs, REST fallback, and demo mode."""

import json
import logging
import re
from typing import Callable, Type, TypeVar

import httpx
from pydantic import BaseModel

from app.config import Settings

logger = logging.getLogger("strategy_advisor.llm")

T = TypeVar("T", bound=BaseModel)


class LLMService:
    """Wrapper around Google Gemini (LangChain or direct REST) with demo fallback."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._chat_model = None
        self._rest_enabled = False

        if not settings.is_demo_mode:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI

                self._chat_model = ChatGoogleGenerativeAI(
                    model=settings.gemini_model,
                    google_api_key=settings.google_api_key,
                    temperature=0.3,
                    max_retries=2,
                )
                logger.info("Initialized Gemini ChatModel (%s)", settings.gemini_model)
            except ImportError:
                self._rest_enabled = True
                logger.info(
                    "langchain_google_genai not installed; using Gemini REST API (%s)",
                    settings.gemini_model,
                )
            except Exception as exc:
                logger.error("Failed to initialize Gemini ChatModel: %s", exc)
                self._rest_enabled = True

    @property
    def active_mode(self) -> str:
        if self._chat_model is not None or self._rest_enabled:
            return "gemini"
        return "demo"

    def _invoke_gemini_rest(self, system_prompt: str, user_prompt: str, schema_json: str | None = None) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent?key={self.settings.google_api_key}"
        )
        prompt_text = user_prompt
        gen_cfg: dict = {"temperature": 0.3}
        if schema_json:
            gen_cfg["responseMimeType"] = "application/json"
            prompt_text = (
                f"{user_prompt}\n\nRespond strictly with valid JSON conforming to this JSON Schema:\n{schema_json}"
            )

        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": prompt_text}]}],
            "generationConfig": gen_cfg,
        }
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    def invoke_structured(
        self,
        schema_cls: Type[T],
        system_prompt: str,
        user_prompt: str,
        demo_factory: Callable[[], T],
    ) -> T:
        """Invoke Gemini with strict Pydantic structured output, or demo fallback if unconfigured."""
        if self._chat_model is None and not self._rest_enabled:
            logger.info("Running %s in demo mode (no active Gemini key)", schema_cls.__name__)
            return demo_factory()

        try:
            if self._chat_model is not None:
                structured_llm = self._chat_model.with_structured_output(schema_cls)
                result = structured_llm.invoke([("system", system_prompt), ("human", user_prompt)])
                if isinstance(result, schema_cls):
                    return result
                return schema_cls.model_validate(result)

            raw_json = self._invoke_gemini_rest(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                schema_json=json.dumps(schema_cls.model_json_schema()),
            )
            return schema_cls.model_validate_json(raw_json)
        except Exception as exc:
            logger.exception("Gemini structured invocation failed for %s: %s", schema_cls.__name__, exc)
            raise RuntimeError(f"Gemini agent call failed for {schema_cls.__name__}: {exc}") from exc

    def invoke_chat(
        self,
        system_prompt: str,
        history: list[dict[str, str]],
        user_message: str,
        strategy_context: str,
    ) -> str:
        """Generate a grounded follow-up advisor response about the strategy session."""
        if self._chat_model is None and not self._rest_enabled:
            return _demo_chat_reply(user_message, strategy_context)

        try:
            full_system = f"{system_prompt}\n\n=== GENERATED STRATEGY CONTEXT ===\n{strategy_context}"
            if self._chat_model is not None:
                messages: list[tuple[str, str]] = [("system", full_system)]
                for msg in history[-10:]:
                    role = "human" if msg["role"] == "user" else "assistant"
                    messages.append((role, msg["content"]))
                messages.append(("human", user_message))
                response = self._chat_model.invoke(messages)
                content = getattr(response, "content", str(response))
                return content if isinstance(content, str) else str(content)

            history_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history[-10:])
            prompt = f"Conversation History:\n{history_text}\n\nUSER: {user_message}" if history_text else user_message
            return self._invoke_gemini_rest(system_prompt=full_system, user_prompt=prompt)
        except Exception as exc:
            logger.exception("Gemini chat failed: %s", exc)
            raise RuntimeError(f"Advisor chat failed: {exc}") from exc


def _demo_chat_reply(user_message: str, strategy_context: str) -> str:
    """Provide a helpful context-aware reply when running in offline demo mode."""
    lowered = user_message.lower()
    name_match = re.search(r"Startup Name:\s*(.+)", strategy_context)
    startup_name = name_match.group(1).strip() if name_match else "your startup"

    if any(k in lowered for k in ("price", "pricing", "monetiz", "revenue")):
        return (
            f"For **{startup_name}**, the recommended hybrid SaaS + usage pricing keeps entry friction low "
            "with a Starter tier while capturing expansion revenue from team seats and automated workflows. "
            "Consider running a 14-day reverse trial with 5 design partners to validate willingness to pay "
            "before locking annual pricing."
        )
    if any(k in lowered for k in ("cost", "burn", "break", "fund", "budget", "financial")):
        return (
            f"Looking at **{startup_name}**'s financial plan, keeping early fixed burn lean under $12K/mo "
            "preserves 18+ months of runway on a pre-seed raise. Focus first on hitting your break-even "
            "customer milestone through founder-led outbound before scaling paid acquisition."
        )
    if any(k in lowered for k in ("compet", "moat", "swot", "risk")):
        return (
            f"To defend **{startup_name}** against incumbents, double down on vertical workflow depth and "
            "proprietary feedback data rather than competing on generic features. Prioritize mitigating your "
            "top validation risk via customer discovery interviews with 15 target buyers."
        )
    return (
        f"Based on **{startup_name}**'s strategy report, your highest-leverage next step is to validate "
        "the core problem hypothesis with 10-15 target users, ship a focused MVP covering the primary "
        "differentiator, and track activation plus Week-4 retention before scaling GTM spend. "
        "*(Note: Running in offline Demo Mode — add a `GOOGLE_API_KEY` in `backend/.env` for live Gemini 2.5 reasoning.)*"
    )
