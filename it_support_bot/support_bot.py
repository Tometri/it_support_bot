from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any
from urllib import request

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "knowledge_base"


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def load_knowledge_base() -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []
    for file_path in sorted(DOCS_DIR.glob("*.md")):
        text = file_path.read_text(encoding="utf-8")
        sections = [section.strip() for section in re.split(r"\n\s*\n", text) if section.strip()]
        title = file_path.stem.replace("_", " ").title()
        for index, section in enumerate(sections, start=1):
            if len(normalize_text(section)) < 60:
                continue
            chunks.append({
                "title": title,
                "section": index,
                "content": normalize_text(section),
            })

    if not chunks:
        raise FileNotFoundError(f"No knowledge base documents were found under {DOCS_DIR}")
    return chunks


def score_chunk(question: str, chunk: dict[str, Any]) -> float:
    q_tokens = set(tokenize(question))
    if not q_tokens:
        return 0.0

    text = (chunk["title"] + " " + chunk["content"]).lower()
    terms = tokenize(text)
    counts = {}
    for term in terms:
        counts[term] = counts.get(term, 0) + 1

    score = 0.0
    for q_term in q_tokens:
        match_count = counts.get(q_term, 0)
        if match_count:
            score += match_count * 3.0
        if q_term in text:
            score += 0.5

    if "password" in q_tokens and "password" in text:
        score += 4.0
    if "vpn" in q_tokens and "vpn" in text:
        score += 4.0
    if "error" in q_tokens and "error" in text:
        score += 4.0
    if "reset" in q_tokens and "reset" in text:
        score += 3.0

    return score


def retrieve_documents(question: str, limit: int = 3) -> list[dict[str, Any]]:
    chunks = load_knowledge_base()
    matches = []
    for chunk in chunks:
        score = score_chunk(question, chunk)
        if score > 0:
            matches.append((score, chunk))

    matches.sort(key=lambda item: item[0], reverse=True)
    selected = [chunk for _, chunk in matches[:limit]]
    return selected or chunks[:limit]


def build_prompt(question: str, relevant_context: list[dict[str, Any]]) -> str:
    context = "\n\n".join(
        f"Source: {item['title']}\n{item['content']}" for item in relevant_context
    )
    return (
        "You are a helpful IT support assistant. Use only the facts in the knowledge base below. "
        "If the answer is not present, say you do not have enough information and suggest the next escalation step. "
        "Keep the response concise, actionable, and aimed at end users.\n\n"
        f"Knowledge base:\n{context}\n\nUser question: {question}\n\n"
        "Answer in plain language. Include a short escalation path if the issue is outside the documentation."
    )


def call_openai(question: str, relevant_context: list[dict[str, Any]]) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": build_prompt(question, relevant_context)},
            {"role": "user", "content": question},
        ],
        "temperature": 0.2,
        "max_tokens": 300,
    }

    request_data = json.dumps(payload).encode("utf-8")
    req = request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=request_data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def fallback_answer(question: str, relevant_context: list[dict[str, Any]]) -> str:
    if not relevant_context:
        return (
            "I could not find a matching answer in the approved knowledge base. "
            "Please contact the IT help desk or submit a ticket with the exact error message, device name, and time of issue."
        )

    context_text = "\n\n".join(
        f"- {item['title']}: {item['content']}" for item in relevant_context
    )
    source_names = ", ".join(item["title"] for item in relevant_context)

    return (
        "Based on the approved knowledge base, here is the most relevant guidance:\n\n"
        f"{context_text}\n\n"
        "If the steps above do not resolve the issue, escalate to the IT help desk or service desk with the exact device, user account, and error code.\n\n"
        f"Sources: {source_names}"
    )


def answer_question(question: str) -> tuple[str, list[str]]:
    relevant_context = retrieve_documents(question)
    llm_answer = call_openai(question, relevant_context)
    if llm_answer:
        sources = [item["title"] for item in relevant_context]
        return llm_answer, sources

    response = fallback_answer(question, relevant_context)
    sources = [item["title"] for item in relevant_context]
    return response, sources


def cli() -> None:
    print("IT Support Bot ready. Type 'quit' to exit.")
    while True:
        question = input("\nAsk a question: ").strip()
        if not question:
            continue
        if question.lower() in {"quit", "exit"}:
            print("Goodbye.")
            break

        answer, sources = answer_question(question)
        print("\nAnswer:")
        print(answer)
        print(f"\nSources: {', '.join(sources)}")


if __name__ == "__main__":
    cli()
