# Terabyte

A Windows desktop personal AI assistant powered by Google's Gemini API, with a desktop chat interface and optional text-to-speech.

## Current features

- Windows desktop application built with Python and Tkinter
- Google Gemini API connection using the official `google-genai` Python SDK
- Conversation context during the current app session
- Optional speech output using the Windows-installed voices exposed by `pyttsx3`
- Local API key configuration in `.env`

## Setup

1. Install Python 3.11 or newer.
2. Copy `.env.example` to `.env`.
3. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey).
4. Put the key after `GEMINI_API_KEY=` in `.env`. Keep the key private.
5. Run `run.bat`.

The setup script installs the packages in `requirements.txt` and starts Terabyte.

## Model and costs

The default model is `gemini-3.8-flash`, Google's current stable Flash model. You can change it using `GEMINI_MODEL` in `.env`. API availability, free usage limits, and pricing depend on Google's current plan, region, and usage. Check [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) before relying on a free tier.

## Security

- Never commit `.env` or share API keys in chat, screenshots, or public repositories.
- If a key is exposed, revoke/delete it in Google AI Studio and create a replacement.
- Keep credentials local; this app reads `GEMINI_API_KEY` from `.env`.
- This starter app does not yet have autonomous computer control or a self-updater.
- Ask before performing consequential actions such as deleting files, sending messages, or making purchases.
