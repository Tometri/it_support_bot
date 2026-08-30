from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from support_bot import answer_question

HTML = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>IT Support Bot</title>
    <style>
      body {
        font-family: Arial, sans-serif;
        max-width: 920px;
        margin: 40px auto;
        padding: 24px;
        background: #f5f7fb;
        color: #1f2937;
      }
      .panel {
        background: white;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 8px 30px rgba(15, 23, 42, 0.08);
      }
      textarea {
        width: 100%;
        min-height: 100px;
        font-size: 16px;
        padding: 12px;
        border-radius: 8px;
        border: 1px solid #cbd5e1;
        box-sizing: border-box;
      }
      button {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 18px;
        font-size: 16px;
        cursor: pointer;
        margin-top: 12px;
      }
      .answer {
        margin-top: 20px;
        padding: 16px;
        background: #eff6ff;
        border-left: 4px solid #2563eb;
        border-radius: 8px;
        white-space: pre-wrap;
      }
      .sources {
        font-size: 0.9rem;
        color: #475569;
        margin-top: 10px;
      }
    </style>
  </head>
  <body>
    <div class="panel">
      <h1>IT Support Bot</h1>
      <p>Ask about password resets, VPN setup, or common support issues.</p>
      <textarea id="question" placeholder="Example: How do I reset my password?"> </textarea>
      <button id="askButton">Ask</button>
      <div id="answer" class="answer">Your answer will appear here.</div>
      <div id="sources" class="sources"></div>
    </div>

    <script>
      const questionEl = document.getElementById('question');
      const answerEl = document.getElementById('answer');
      const sourcesEl = document.getElementById('sources');
      const askButton = document.getElementById('askButton');

      askButton.addEventListener('click', async () => {
        const question = questionEl.value.trim();
        if (!question) {
          answerEl.textContent = 'Please enter a question.';
          sourcesEl.textContent = '';
          return;
        }

        answerEl.textContent = 'Thinking...';
        sourcesEl.textContent = '';

        const response = await fetch('/api/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question })
        });

        const payload = await response.json();
        answerEl.textContent = payload.answer || 'No answer returned.';
        sourcesEl.textContent = payload.sources ? 'Sources: ' + payload.sources.join(', ') : '';
      });
    </script>
  </body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:
        if self.path != "/api/ask":
            self.send_response(404)
            self.end_headers()
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            payload = {"question": ""}

        question = str(payload.get("question", "")).strip()
        answer, sources = answer_question(question)

        response = {"answer": answer, "sources": sources}
        data = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        return


def main() -> None:
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("IT Support Bot web UI is running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
