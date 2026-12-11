#!/usr/bin/env python3
"""Ask Gemini Flash-Lite from the terminal."""

import getpass
import json
import os
import sys
import urllib.error
import urllib.request

MODEL = "gemini-3.5-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def ask_gemini(prompt, api_key, previous_id=None):
    payload = {"model": MODEL, "input": prompt}
    if previous_id:
        payload["previous_interaction_id"] = previous_id

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
            "Api-Revision": "2026-05-20",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.load(response)

    answer = "\n".join(
        part["text"]
        for step in result.get("steps", [])
        if step.get("type") == "model_output"
        for part in step.get("content", [])
        if part.get("type") == "text" and part.get("text")
    )
    return answer, result.get("id")


def send_prompt(prompt, api_key, previous_id=None):
    try:
        answer, interaction_id = ask_gemini(prompt, api_key, previous_id)
    except urllib.error.HTTPError as error:
        hints = {
            400: "Check that the API key is valid.",
            401: "Check that the API key is valid.",
            403: "Check your API key and project permissions in Google AI Studio.",
            404: "Check that your project has access to " + MODEL + ".",
            429: "Check your project's quota or try again later.",
        }
        hint = hints.get(error.code, "Try again later.")
        print(f"Gemini returned HTTP {error.code}. {hint}", file=sys.stderr)
        return None
    except (OSError, ValueError):
        print("Could not read a response from Gemini. Try again.", file=sys.stderr)
        return None

    if not answer:
        print("Gemini returned no text. Try a different prompt.", file=sys.stderr)
        return None
    print(answer)
    return interaction_id


def main():
    if sys.argv[1:] in (["--help"], ["-h"]):
        print('Usage: python3 ask_gemini.py ["one-off prompt"]')
        print("Run without arguments to chat. Type /quit to exit.")
        return 0

    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    if prompt is not None and not prompt.strip():
        print("Enter a prompt to send to Gemini.", file=sys.stderr)
        return 1

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        if not sys.stdin.isatty():
            print("Set GEMINI_API_KEY or run this script in Terminal.", file=sys.stderr)
            return 1
        api_key = getpass.getpass("Gemini API key (hidden): ").strip()
    if not api_key:
        print("A Gemini API key is required.", file=sys.stderr)
        return 1

    if prompt is not None:
        return 0 if send_prompt(prompt, api_key) else 1

    print("Chatting with Gemini Flash-Lite. Type /quit to exit.")
    previous_id = None
    while True:
        try:
            prompt = input("You: ").strip()
        except EOFError:
            print()
            return 0
        if prompt == "/quit":
            return 0
        if prompt:
            previous_id = send_prompt(prompt, api_key, previous_id) or previous_id


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EOFError, KeyboardInterrupt):
        sys.exit(130)
