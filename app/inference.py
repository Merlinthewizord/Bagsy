import logging
from typing import List, Optional, Dict

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
from openai import OpenAI

from .settings import settings
from .personalities import default_persona_system

logger = logging.getLogger("bloomed-terminal.inference")
logging.basicConfig(level=logging.INFO)

_OPENAI_CLIENT = None

_MODEL = None
_TOKENIZER = None

def _device_map():
    return "auto" if torch.cuda.is_available() else {"": "cpu"}

def load_model(model_dir: Optional[str] = None) -> None:
    """
    Lazy-load tokenizer + model into module globals.
    """
    global _MODEL, _TOKENIZER
    if _MODEL is not None and _TOKENIZER is not None:
        return
    mdl = model_dir or settings.model_dir
    logger.info(f"Loading model from: {mdl}")
    _TOKENIZER = AutoTokenizer.from_pretrained(mdl, use_fast=True)
    _MODEL = AutoModelForCausalLM.from_pretrained(
        mdl,
        dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map=_device_map(),
        low_cpu_mem_usage=True,
        trust_remote_code=True,
    )
    logger.info("Model loaded.")

def _chat_template(messages: List[Dict[str, str]]) -> str:
    """
    Use the model's chat template if available; otherwise a simple role-tagged format.
    """
    try:
        return _TOKENIZER.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
    except Exception:
        parts = []
        for m in messages:
            parts.append(f"{m['role'].upper()}: {m['content']}")
        parts.append("ASSISTANT:")
        return "\n".join(parts)

def _ensure_persona_system(messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    If no system prompt is present, inject Bloomed Terminal’s house-voice system.
    """
    if messages and messages[0].get("role") == "system":
        return messages
    sys = default_persona_system()
    return [{"role": "system", "content": sys}, *messages]

def _get_openai_client() -> Optional[OpenAI]:
    """Get or create OpenAI client"""
    global _OPENAI_CLIENT

    if not settings.use_openai or not settings.openai_api_key:
        return None

    if _OPENAI_CLIENT is None:
        _OPENAI_CLIENT = OpenAI(api_key=settings.openai_api_key)
        logger.info("OpenAI client initialized")

    return _OPENAI_CLIENT

def _generate_openai(
    messages: List[Dict[str, str]],
    max_tokens: int,
    temperature: float,
    top_p: float,
    stop: Optional[List[str]] = None,
) -> str:
    """Generate using OpenAI API"""
    client = _get_openai_client()
    if not client:
        raise ValueError("OpenAI client not initialized")

    try:
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            stop=stop
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        raise

def generate(
    messages: List[Dict[str, str]],
    max_new_tokens: Optional[int] = None,
    temperature: Optional[float] = None,
    top_p: Optional[float] = None,
    stop: Optional[List[str]] = None,
) -> str:
    """
    Core text generation: returns assistant content as a string.
    """
    messages = _ensure_persona_system(messages)

    max_new_tokens = int(max_new_tokens or settings.max_new_tokens)
    temperature = float(temperature if temperature is not None else settings.temperature)
    top_p = float(top_p if top_p is not None else settings.top_p)

    # Use OpenAI if enabled
    if settings.use_openai:
        logger.info("Using OpenAI API for generation")
        return _generate_openai(messages, max_new_tokens, temperature, top_p, stop)

    # Otherwise use local model
    logger.info("Using local model for generation")
    global _MODEL, _TOKENIZER
    if _MODEL is None or _TOKENIZER is None:
        load_model()

    # Add default stop sequences to prevent multi-turn generation
    if stop is None:
        stop = []
    default_stops = ["\nUser:", "\nYou:", "\nHuman:", "\nAssistant:", "\n\n\n"]
    stop = list(set(stop + default_stops))

    prompt = _chat_template(messages)
    inputs = _TOKENIZER([prompt], return_tensors="pt")
    inputs = {k: v.to(_MODEL.device) for k, v in inputs.items()}

    gen_cfg = GenerationConfig(
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        top_p=top_p,
        do_sample=True,
        pad_token_id=_TOKENIZER.eos_token_id,
        eos_token_id=_TOKENIZER.eos_token_id,
    )

    with torch.inference_mode():
        output = _MODEL.generate(**inputs, generation_config=gen_cfg)

    full_text = _TOKENIZER.decode(output[0], skip_special_tokens=True)

    # Trim prompt echo - the full prompt should not be in the output
    if full_text.startswith(prompt):
        text = full_text[len(prompt):].strip()
    else:
        text = full_text

    # Try to extract only the assistant's last response
    # Split by common role markers to find sections
    import re

    # Look for the LAST assistant response in the text
    # Common patterns: "assistant:", "ASSISTANT:", "<|assistant|>", etc.
    assistant_pattern = r'(?i)(?:^|\n)(?:assistant|<\|assistant\|>|<assistant>|\[assistant\])[\s:]*(.+?)(?=\n(?:user|system|<\|user\|>|<\|system\|>|\[user\]|\[system\]|$)|$)'
    matches = list(re.finditer(assistant_pattern, text, re.DOTALL))

    if matches:
        # Take the last assistant response
        text = matches[-1].group(1).strip()
    else:
        # Fallback: look for simple markers
        markers = ["assistant:", "ASSISTANT:", "<|assistant|>", "[assistant]"]
        for marker in markers:
            if marker.lower() in text.lower():
                idx = text.lower().rfind(marker.lower())  # Use rfind to get the LAST occurrence
                text = text[idx + len(marker):].strip()
                break

    # Remove any trailing user/system prompts
    for marker in ["user:", "USER:", "You:", "SYSTEM:", "system:"]:
        if marker.lower() in text.lower():
            idx = text.lower().find(marker.lower())
            if idx > 0:  # Only trim if it's not at the start
                text = text[:idx].strip()
                break

    # Apply stop tokens if provided
    if stop:
        for token in stop:
            idx = text.find(token)
            if idx != -1:
                text = text[:idx]
                break

    return text.strip()
