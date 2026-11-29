"""Duke, the AI agent.

Two modes:
- Local mode (no API key): keyword replies + built-in tools.
  Start a message with /toolname to call a tool, e.g. `/hitung 12*8`.
- LLM mode (OPENAI_API_KEY set): Duke answers through the OpenAI
  chat API and can call its tools when the model asks for them.

Nothing here is a black box: the whole agent is ~150 lines.
"""

import json
import os
import urllib.request

from .tools import TOOLS

SYSTEM_PROMPT = (
    "You are Duke, a friendly AI agent. "
    "You help your user with short, direct answers. "
    "You can call tools by replying with a single JSON object like "
    '{"tool": "hitung", "arg": "12*8"}. '
    "Available tools: waktu (current time), hitung (calculator), "
    "sapa (greet someone)."
)


class Duke:
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    @property
    def llm_enabled(self):
        return bool(self.api_key)

    def _llm_reply(self, user_text):
        """One OpenAI chat completion, with a single tool-call round."""
        self.history.append({"role": "user", "content": user_text})
        payload = {
            "model": self.model,
            "messages": self.history,
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": (fn.__doc__ or "").strip(),
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "arg": {"type": "string"},
                            },
                        },
                    },
                }
                for name, fn in TOOLS.items()
            ],
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        message = data["choices"][0]["message"]
        self.history.append(message)
        tool_calls = message.get("tool_calls") or []
        if tool_calls:
            results = []
            for call in tool_calls:
                fn_name = call["function"]["name"]
                args = json.loads(call["function"]["arguments"] or "{}")
                result = TOOLS[fn_name](args.get("arg", ""))
                results.append(f"[{fn_name}] {result}")
                self.history.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": result,
                    }
                )
            return "\n".join(results)
        return message.get("content", "")

    def _local_reply(self, user_text):
        """No API key: slash-commands for tools, short replies otherwise."""
        text = user_text.strip()
        if text.startswith("/"):
            parts = text[1:].split(" ", 1)
            name, arg = parts[0], (parts[1] if len(parts) > 1 else "")
            if name in TOOLS:
                return TOOLS[name](arg)
            return (
                f"Tool '{name}' tidak dikenal. "
                f"Tool yang ada: {', '.join(sorted(TOOLS))}."
            )
        lowered = text.lower()
        if any(w in lowered for w in ("halo", "hai", "hi", "hello")):
            return TOOLS["sapa"]("")
        if "jam" in lowered or "waktu" in lowered or "pukul" in lowered:
            return TOOLS["waktu"]("")
        return (
            "Duke jalan dalam mode lokal (tanpa API key). "
            "Coba perintah tool, contoh: /hitung 12*8, /waktu, /sapa Reza. "
            "Atau isi OPENAI_API_KEY di .env supaya Duke bisa jawab bebas."
        )

    def reply(self, user_text):
        if self.llm_enabled:
            return self._llm_reply(user_text)
        return self._local_reply(user_text)

    def repl(self):
        mode = "LLM" if self.llm_enabled else "lokal"
        print(f"Duke v{__import__('duke').__version__} — mode {mode}.")
        print("Ketik 'keluar' untuk berhenti. Tool: /hitung, /waktu, /sapa.")
        while True:
            try:
                user_text = input("kamu> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nDuke pamit dulu. Sampai jumpa!")
                break
            if not user_text:
                continue
            if user_text.lower() in ("keluar", "exit", "quit"):
                print("Duke pamit dulu. Sampai jumpa!")
                break
            try:
                print(f"duke> {self.reply(user_text)}")
            except Exception as exc:  # noqa: BLE001 — keep the REPL alive
                print(f"duke> Maaf, ada error: {exc}")
