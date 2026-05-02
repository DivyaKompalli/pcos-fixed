import requests
import json

def chat_completion(messages, openrouter_key=None, hf_key=None, system_prompt=None):
    """
    Generate chat completion using OpenRouter with a fallback to Hugging Face.
    messages: list of dicts [{"role": "user"/"assistant"/"system", "content": "message"}]
    """
    
    # Prepend system prompt if provided
    formatted_messages = []
    if system_prompt:
        formatted_messages.append({"role": "system", "content": system_prompt})
        
    for msg in messages:
        # Convert "model" role to "assistant" for standard OpenAI format
        role = msg.get("role", "user")
        if role == "model":
            role = "assistant"
        formatted_messages.append({"role": role, "content": msg.get("content", "")})

    error_logs = []

    # Try OpenRouter
    if openrouter_key and openrouter_key != "paste_your_api_key_here":
        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {openrouter_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "google/gemini-2.5-flash-free", # Free tier model on OpenRouter
                    "messages": formatted_messages
                },
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            error_logs.append(f"OpenRouter Error: {e}")

    # Try Hugging Face
    if hf_key and hf_key != "paste_your_hf_key_here":
        try:
            # Using meta-llama/Llama-3.2-3B-Instruct which is available on free HF Inference API
            response = requests.post(
                url="https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-3B-Instruct/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {hf_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "meta-llama/Llama-3.2-3B-Instruct",
                    "messages": formatted_messages,
                    "max_tokens": 512
                },
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            error_logs.append(f"HuggingFace Error: {e}")

    # Fallback to completely free Pollinations API
    try:
        response = requests.post(
            url="https://text.pollinations.ai/openai",
            json={
                "model": "openai",
                "messages": formatted_messages,
                "max_tokens": 512
            },
            timeout=20
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        error_logs.append(f"Pollinations Error: {e}")

    if not openrouter_key and not hf_key:
        raise Exception(f"No API keys provided, and completely free fallback failed. Logs: {' | '.join(error_logs)}")
    
    raise Exception(f"All API providers failed. Logs: {' | '.join(error_logs)}")
