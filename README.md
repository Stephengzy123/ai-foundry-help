# AI Foundry Help

`ask_gemini.py` lets you chat with Gemini 3.5 Flash-Lite from your terminal.

## Setup

Install Python 3 and create or copy a Gemini API key in [Google AI Studio](https://aistudio.google.com/api-keys). The script uses Python's standard library.

## Start a chat

From the repository folder, run:

```sh
python3 ask_gemini.py
```

If `GEMINI_API_KEY` is already set, the script uses it. Otherwise, paste your API key at the hidden prompt. Keep your key private and out of Git.

Type a message at the `You:` prompt and press Enter. You can ask follow-up questions in the same session. Type `/quit` to exit.

To send a single prompt from the command line, run:

```sh
python3 ask_gemini.py "Explain how rainbows form"
```
