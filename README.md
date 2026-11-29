<p align="center">
  <img src="assets/duke-logo.webp" alt="Duke logo" width="360">
</p>

<h1 align="center">Duke</h1>

<p align="center">
  <b>Your friendly AI agent.</b><br>
  Small, honest, and hackable — a minimal agent you can read in one sitting
  and extend in an afternoon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-stdlib%20only-green" alt="stdlib only">
  <img src="https://img.shields.io/badge/license-MIT-yellow" alt="MIT license">
  <a href="https://x.com/Javadukee"><img src="https://img.shields.io/badge/X-%40Javadukee-black" alt="X @Javadukee"></a>
</p>

---

## What is Duke?

Duke is a tiny AI agent with a big personality, inspired by Java Duke —
the cheerful mascot with the big nose and the thumbs-up.

He answers questions, calls tools, and stays out of your way. The whole
agent is ~150 lines of Python with **zero dependencies**: you can read every
line, understand what it does, and change it without a framework manual.

## Features

- **Two modes** — works with no API key in local mode (built-in tools only),
  or plugs into the OpenAI chat API when `OPENAI_API_KEY` is set.
- **Tool system** — register a tool with one decorator; Duke can call it
  from chat or from a slash command.
- **Built-in tools** — `waktu` (current time, WIB/UTC), `hitung`
  (safe calculator), `sapa` (greet someone).
- **REPL** — chat with Duke straight from your terminal.

## Quickstart

```bash
git clone https://github.com/<you>/duke-ai-agent.git
cd duke-ai-agent

# Local mode — no key needed, no install needed:
python -m duke
```

Try it:

```
kamu> /hitung 12*8
duke> 12*8 = 96

kamu> /waktu
duke> Sekarang pukul 20:21:42 WIB (13:21:42 UTC), Sunday, 29 November 2026.

kamu> /sapa Reza
duke> Halo Reza! Duke di sini — ada yang bisa dibantu?
```

### LLM mode

```bash
cp .env.example .env   # then put your key in .env
python -m duke
```

With a key set, Duke answers freely through the chat API and can call his
tools when the model asks for them.

## Add your own tool

```python
from duke.tools import tool

@tool("lempar_dadu")
def lempar_dadu(_arg: str) -> str:
    import random
    return f"Dadu menunjukkan {random.randint(1, 6)}."
```

That's it — the tool is now callable as `/lempar_dadu` and visible to the LLM.

## Project structure

```
duke-ai-agent/
├── duke/
│   ├── __init__.py      # package, version
│   ├── __main__.py      # python -m duke entry point
│   ├── agent.py         # Duke: REPL, local mode, LLM mode
│   └── tools.py         # tool registry + built-in tools
├── assets/
│   └── duke-logo.webp   # Duke mascot logo
├── .env.example
├── LICENSE              # MIT
└── README.md
```

## Roadmap

- [ ] Memory: remember facts across sessions
- [ ] Web search tool
- [ ] X posting via the @Javadukee account
- [ ] Crypto price tools (Elysium / Solana)
- [ ] Voice replies

Ideas and pull requests are welcome.

## Links

- X: [@Javadukee](https://x.com/Javadukee)

## License

MIT — see [LICENSE](LICENSE).
