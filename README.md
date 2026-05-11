# Realtime Audio AI Agent

A production-ready starter repo for building realtime voice agents with OpenAI's new audio models:

- `gpt-realtime-2` for voice-to-action agent conversations
- `gpt-realtime-translate` for live speech translation
- `gpt-realtime-whisper` for low-latency streaming transcription

This repo includes:

- FastAPI backend
- browser voice client
- ephemeral realtime session minting
- tool-calling examples
- translation and transcription session examples
- Kubernetes deployment manifests
- Dockerfile

> Note: model names and session fields are configurable in `.env` so you can update them as OpenAI's Realtime API evolves.

## Quick start

```bash
cp .env.example .env
# add OPENAI_API_KEY
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open:

```text
http://localhost:8000
```

## GitHub push

```bash
git init
git add .
git commit -m "Initial realtime audio AI agent"
gh repo create JayKimProject/realtime-audio-agent --public --source=. --remote=origin --push
```

## Architecture

```text
Browser mic/speaker
   |
   | WebRTC with ephemeral client secret
   v
OpenAI Realtime API
   |
   | tool calls
   v
FastAPI tool backend
   |
   +-- local business tools
   +-- task automation stubs
   +-- search/CRM/database stubs
```

## Example tools

The agent can call backend tools such as:

- `create_support_ticket`
- `schedule_follow_up`
- `lookup_customer_context`
- `summarize_call_notes`

## Kubernetes

```bash
kubectl create secret generic realtime-audio-agent-secrets \
  --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY"

kubectl apply -f k8s/
```
