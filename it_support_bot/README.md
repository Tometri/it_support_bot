# IT Support Bot Prototype

This project demonstrates a small IT support chatbot built from a curated knowledge base and a retrieval layer. The bot answers common support questions like password resets, VPN setup, and known error codes.

## How it works

- Reads a small set of approved support documents from `knowledge_base/`
- Retrieves the most relevant document sections for the user question
- Uses an optional OpenAI call when `OPENAI_API_KEY` is present
- Falls back to a deterministic answer from the knowledge base if no LLM key is available

## Files

- `support_bot.py` — CLI bot logic
- `web_app.py` — simple local web UI
- `knowledge_base/` — source documents
- `examples/example_conversations.md` — sample questions and answers
- `limitations.md` — risk and escalation notes

## Run the CLI

```bash
cd C:\Users\lsmus\it_support_bot
python support_bot.py
```

Example questions:

- How do I reset my password?
- How do I set up the VPN on my laptop?
- What does error code 0x80070005 mean?

## Run the web UI

```bash
cd C:\Users\lsmus\it_support_bot
python web_app.py
```

Then open http://127.0.0.1:8000 in a browser.

## Optional LLM mode

If you want the bot to use a hosted model instead of the built-in fallback:

```bash
set OPENAI_API_KEY=your_key_here
set OPENAI_MODEL=gpt-4o-mini
python support_bot.py
```

On macOS/Linux use `export` instead of `set`.

## Limitations

This is a rule-based prototype for a narrow support domain. It is not meant for live production support without review, guardrails, and monitoring. See `limitations.md` for details.
