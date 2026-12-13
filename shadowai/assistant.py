import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from .config import MODEL_NAME, SYSTEM_PROMPT

class Assistant:
    """Wrap Groq chat and local conversation export."""
    def __init__(self):
        # Load a project-local key once at startup; process environment takes precedence.
        env_file = Path(__file__).resolve().parent.parent / ".env"
        load_dotenv(env_file, override=True)
        key = os.getenv("GROQ_API_KEY", "").strip()
        self.client = Groq(api_key=key) if key else None
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
    def reply(self, prompt):
        if not self.client:
            raise RuntimeError(
                "AI chat needs a Groq API key. Copy .env.example to .env, add your "
                "key to GROQ_API_KEY, save it, and restart ShadowAI."
            )
        self.history.append({"role": "user", "content": prompt})
        try:
            result = self.client.chat.completions.create(
                model=MODEL_NAME, messages=self.history, temperature=0.6, max_tokens=700)
            answer = result.choices[0].message.content or "I couldn't form a response."
            self.history.append({"role": "assistant", "content": answer})
            return answer
        except Exception as exc:
            self.history.pop()
            status = getattr(exc, "status_code", None)
            if status == 401:
                raise RuntimeError(
                    "Groq rejected the API key (HTTP 401). Create or copy a valid key "
                    "from console.groq.com, set GROQ_API_KEY in the terminal that "
                    "launches ShadowAI, then restart the app."
                ) from exc
            if status == 404:
                raise RuntimeError(
                    f"Groq could not find model {MODEL_NAME!r}. Check the model ID "
                    "in shadowai/config.py against Groq's supported models."
                ) from exc
            raise
    def reset(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
    def export(self):
        folder = Path("exports")
        folder.mkdir(exist_ok=True)
        path = folder / f"conversation-{datetime.now():%Y%m%d-%H%M%S}.txt"
        lines = [f'{m["role"].title()}: {m["content"]}' for m in self.history
                 if m["role"] in ("user", "assistant")]
        path.write_text("\n\n".join(lines), encoding="utf-8")
        return path.resolve()
