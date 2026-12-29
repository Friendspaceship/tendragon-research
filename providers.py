"""One fresh request per call. Return only the answer and model identifier."""
import json
import os
import subprocess
import tempfile
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def post(url, data, headers=None):
    req = Request(url, json.dumps(data).encode(), {"Content-Type": "application/json", **(headers or {})})
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=480) as response:
        return json.load(response)


def ask(spec, prompt):
    provider, _, model = spec.partition(":")
    if not model or model.startswith("-"):
        raise ValueError("use provider:model")
    messages = [{"role": "user", "content": prompt}]
    if provider == "ollama":
        # Only an installed local tag. No automatic download.
        if "cloud" in model.lower():
            raise ValueError("choose a local model")
        data = post("http://127.0.0.1:11434/api/chat", {
            "model": model, "messages": messages, "stream": False, "think": False,
            "options": {"seed": 17, "temperature": 0, "num_predict": 768}})
        if not data.get("done") or data.get("done_reason") == "length":
            raise ValueError("incomplete Ollama response")
        return data["message"]["content"], data["model"]
    if provider == "openai":
        data = post("https://api.openai.com/v1/chat/completions",
                    {"model": model, "messages": messages, "store": False},
                    {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
        choice = data["choices"][0]
        if choice["finish_reason"] != "stop":
            raise ValueError("incomplete OpenAI response")
        return choice["message"]["content"], data["model"]
    if provider == "claude":
        with tempfile.TemporaryDirectory() as work:
            proc = subprocess.run(
                ["claude", "-p", "--model", model, "--safe-mode", "--tools", "",
                 "--strict-mcp-config", "--no-session-persistence", "--output-format", "json",
                 "--system-prompt", "You are a research participant. Follow the supplied task."],
                input=prompt, text=True, capture_output=True, timeout=240, cwd=work)
        if proc.returncode:
            raise RuntimeError("Claude request failed. Check CLI login, flags and model access.")
        data = json.loads(proc.stdout)
        if data.get("is_error") or data.get("stop_reason") == "max_tokens":
            raise ValueError("incomplete Claude response")
        names = list(data.get("modelUsage", {}))
        return data["result"], names[0] if len(names) == 1 else model
    raise ValueError("unknown provider")
