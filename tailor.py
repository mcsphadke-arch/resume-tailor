#!/usr/bin/env python3
"""Resume Tailoring Agent — takes a job description, outputs a customized resume."""

import json
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

from config import (
    OLLAMA_API_KEY,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    SYSTEM_PROMPT,
    TAILORED_DIR,
    TOOL_DEFINITIONS,
)
from tools.jd_parser import parse_job_description
from tools.resume_writer import write_tailored_resume

load_dotenv()

TOOL_HANDLERS = {
    "parse_job_description": lambda args: parse_job_description(args["jd_text"]),
    "write_tailored_resume": lambda args: write_tailored_resume(args, output_dir=TAILORED_DIR),
}


def _execute_tool(tool_name: str, arguments: dict) -> str:
    handler = TOOL_HANDLERS.get(tool_name)
    if not handler:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    try:
        result = handler(arguments)
        if hasattr(result, "__fspath__"):
            return json.dumps({"resume_path": str(result), "status": "success"})
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": f"Tool {tool_name} failed: {str(e)}"})


def _call_ollama(messages: list[dict]) -> dict:
    headers = {"Content-Type": "application/json"}
    if OLLAMA_API_KEY:
        headers["Authorization"] = f"Bearer {OLLAMA_API_KEY}"

    resp = httpx.post(
        f"{OLLAMA_BASE_URL}/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "tools": TOOL_DEFINITIONS,
        },
        headers=headers,
        timeout=180.0,
    )
    resp.raise_for_status()
    return resp.json()


def agent_turn(jd_text: str) -> str:
    """Run one full agent turn. Returns the final text reply."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Tailor my resume for this job description:\n\n{jd_text}"},
    ]

    while True:
        response = _call_ollama(messages)
        msg = response.get("message", {})
        tool_calls = msg.get("tool_calls")

        if tool_calls:
            messages.append(msg)
            for tc in tool_calls:
                fn = tc.get("function", {})
                tool_name = fn.get("name", "")
                arguments = fn.get("arguments", {})
                if isinstance(arguments, str):
                    arguments = json.loads(arguments)

                print(f"  -> {tool_name}...", flush=True)
                result = _execute_tool(tool_name, arguments)
                messages.append({"role": "tool", "content": result})
        else:
            return msg.get("content", "No response generated.")


def run_cli() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Resume Tailoring Agent")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--jd", type=str, help="Job description text (inline)")
    group.add_argument("--jd-file", type=str, help="Path to a .txt file containing the job description")
    args = parser.parse_args()

    jd_text = Path(args.jd_file).read_text(encoding="utf-8") if args.jd_file else args.jd

    print("Resume Tailoring Agent")
    print(f"Using model: {OLLAMA_MODEL} (make sure 'ollama serve' is running)")
    print("Analyzing job description and tailoring resume...")
    try:
        reply = agent_turn(jd_text)
        print("\n" + reply)
    except httpx.ConnectError:
        print("Error: Cannot connect to Ollama. Is 'ollama serve' running?", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    run_cli()
