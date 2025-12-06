<a href="https://livekit.io/">
  <img src="./.github/assets/livekit-mark.png" alt="LiveKit logo" width="100" height="100">
</a>

# Auditfy Nova - LiveKit Voice AI Agent

**Nova** is an advanced multimodal orchestrator for the Auditfy OS platform, built with [LiveKit Agents for Python](https://github.com/livekit/agents) and [LiveKit Cloud](https://cloud.livekit.io/).

## What is Nova?

Nova is the primary intelligent collaborator inside Auditfy OS, designed to assist consultants and organizations by:
- **Orchestrating AI tools** - Driver trees, opportunity matrices, deep dives, roadmaps, financial analysis
- **Analyzing data** - Multi-tenant business intelligence with context-aware reasoning
- **Generating insights** - Audit frameworks, KPI mapping, pattern detection
- **Taking action** - Meeting scheduling, task creation, report generation

## Key Features

- **🎙️ Voice-First Interface** - Natural conversation with OpenAI GPT-4o LLM
- **👁️ Real-Time Vision** - Nova can SEE you through camera and screen share with OpenAI Vision API
- **🗣️ Male Voice (OpenAI "Onyx")** - Professional, deep male TTS voice
- **🎧 AssemblyAI STT** - High-accuracy speech-to-text transcription
- **🧠 NovaOrchestrator** - Advanced system prompt with multimodal awareness
- **🔧 Multi-Agent Tools** - Access to specialized AI agents for consulting deliverables
- **🏢 Multi-Tenant Safe** - Organization/business/contact-level data isolation
- **📊 Audit Intelligence** - Deep expertise in discovery calls, opportunity analysis, roadmaps
- **🔄 Context Synthesis** - Combines data from CRM, communications, meetings, and knowledge bases

## 👁️ Vision Capabilities

Nova has **real-time multimodal vision** powered by OpenAI Vision API (GPT-4o):

### What Nova Can See:
- **Camera Feed** - Clothing details, logos, text on shirts, facial expressions, accessories
- **Screen Share** - UI elements, applications, documents, text, diagrams, code
- **Environment** - Lighting, room type, background objects, indoor/outdoor setting
- **Objects** - Items being held, tools, devices, papers, products

### How Vision Works:
1. **Video Frame Processing**: Captures frames from camera or screen share every 3 seconds
2. **OpenAI Vision Analysis**: Sends frames to GPT-4o Vision API with detailed prompts
3. **Function Tool Integration**: Nova calls `get_current_vision()` when asked about visual content
4. **Natural Responses**: Nova speaks what she sees in natural conversation

### Vision Priorities:
- **Screen Share** is prioritized over camera when both are active
- **Camera** is used as fallback or when no screen share is available
- Vision descriptions are stored and can be referenced throughout the conversation

### Try It:
Ask Nova:
- "Can you see me?"
- "What am I wearing?"
- "Describe my screen"
- "What's on my screen right now?"
- "Do you see [object/logo/text]?"

## Architecture

This agent uses **direct API plugins** to avoid LiveKit Cloud gateway rate limits:
- **STT**: AssemblyAI plugin (`livekit-plugins-assemblyai`)
- **LLM**: OpenAI plugin (`livekit-plugins-openai`) with GPT-4o (multimodal)
- **Vision**: OpenAI Vision API (GPT-4o) for real-time visual analysis
- **TTS**: Cartesia plugin (`livekit-plugins-cartesia`) with "Jace" voice for natural, human-like speech
- **Turn Detection**: LiveKit MultilingualModel
- **VAD**: Silero Voice Activity Detection
- **Noise Cancellation**: LiveKit BVC (Background Voice Cancellation)

This starter app is compatible with any [custom web/mobile frontend](https://docs.livekit.io/agents/start/frontend/) or [SIP-based telephony](https://docs.livekit.io/agents/start/telephony/).

## Coding agents and MCP

This project is designed to work with coding agents like [Cursor](https://www.cursor.com/) and [Claude Code](https://www.anthropic.com/claude-code). 

To get the most out of these tools, install the [LiveKit Docs MCP server](https://docs.livekit.io/mcp).

For Cursor, use this link:

[![Install MCP Server](https://cursor.com/deeplink/mcp-install-light.svg)](https://cursor.com/en-US/install-mcp?name=livekit-docs&config=eyJ1cmwiOiJodHRwczovL2RvY3MubGl2ZWtpdC5pby9tY3AifQ%3D%3D)

For Claude Code, run this command:

```
claude mcp add --transport http livekit-docs https://docs.livekit.io/mcp
```

For Codex CLI, use this command to install the server:
```
codex mcp add --url https://docs.livekit.io/mcp livekit-docs
```

For Gemini CLI, use this command to install the server:
```
gemini mcp add --transport http livekit-docs https://docs.livekit.io/mcp
```

The project includes a complete [AGENTS.md](AGENTS.md) file for these assistants. You can modify this file  your needs. To learn more about this file, see [https://agents.md](https://agents.md).

## Dev Setup

Clone the repository and install dependencies to a virtual environment:

```console
cd agent-starter-python
uv sync
```

### macOS & Rosetta note

If you run `uv sync` from a Rosetta or Intel-only Python build, macOS reports the
platform tag `macosx_10_16_x86_64`, which prevents `onnxruntime` from finding a
compatible wheel (the sync fails with “Distribution `onnxruntime` ... can't be
installed because it doesn't have a wheel for the current platform”). Fix this by
letting uv provision a universal macOS interpreter and pointing the project at it
during the first sync:

```console
uv python install 3.12             # downloads cpython-3.12.12-macos-aarch64-none
uv sync --python cpython-3.12.12-macos-aarch64-none
```

Once the `.venv` has been created with the managed interpreter, subsequent
`uv sync` runs can omit the `--python` flag.

Sign up for [LiveKit Cloud](https://cloud.livekit.io/) then set up the environment by copying `.env.example` to `.env.local` and filling in the required keys:

### Required Environment Variables

```bash
# LiveKit Cloud credentials
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret

# OpenAI (for LLM and Vision)
OPENAI_API_KEY=sk-your-openai-key

# AssemblyAI (for STT)
ASSEMBLYAI_API_KEY=your-assemblyai-key

# Cartesia (for TTS - natural voice)
CARTESIA_API_KEY=your-cartesia-api-key
```

You can load the LiveKit environment automatically using the [LiveKit CLI](https://docs.livekit.io/home/cli/cli-setup):

```bash
lk cloud auth
lk app env -w -d .env.local
```

**Note**: This project requires **OpenAI**, **AssemblyAI**, and **Cartesia** API keys to bypass LiveKit Cloud gateway rate limits and ensure reliable, natural-sounding voice performance.

## Run the agent

Before your first run, you must download certain models such as [Silero VAD](https://docs.livekit.io/agents/build/turns/vad/) and the [LiveKit turn detector](https://docs.livekit.io/agents/build/turns/turn-detector/):

```console
uv run python src/agent.py download-files
```

Next, run this command to speak to your agent directly in your terminal:

```console
uv run python src/agent.py console
```

### ⚠️ Important: Audio Feedback Prevention

When testing in **console mode** with audio/voice:
- **ALWAYS wear headphones** 🎧
- If you use speakers, your microphone will pick up Nova's voice output
- This creates an audio feedback loop where Nova hears herself and responds to herself
- Use `--text` flag for text-only testing: `uv run python src/agent.py console --text`
- Press `Ctrl+T` during a session to toggle between text and audio modes

### Running Modes

**Console Mode (Local Testing)**:
```console
# Text mode (type messages)
uv run python src/agent.py console --text

# Audio mode (speak with microphone - WEAR HEADPHONES!)
uv run python src/agent.py console
```

**Worker Mode (Connect to LiveKit Cloud)**:
```console
# Development mode with hot reload
uv run python src/agent.py dev

# Production mode (connects to LiveKit Cloud rooms)
uv run python src/agent.py start
```

When using `start` or `dev` mode, Nova will automatically connect to your LiveKit Cloud project and be available in:
- LiveKit Agents Playground: https://agents-playground.livekit.io/
- Your LiveKit Cloud dashboard rooms
- Any connected web/mobile frontend

## Frontend & Telephony

Get started quickly with our pre-built frontend starter apps, or add telephony support:

| Platform | Link | Description |
|----------|----------|-------------|
| **Web** | [`livekit-examples/agent-starter-react`](https://github.com/livekit-examples/agent-starter-react) | Web voice AI assistant with React & Next.js |
| **iOS/macOS** | [`livekit-examples/agent-starter-swift`](https://github.com/livekit-examples/agent-starter-swift) | Native iOS, macOS, and visionOS voice AI assistant |
| **Flutter** | [`livekit-examples/agent-starter-flutter`](https://github.com/livekit-examples/agent-starter-flutter) | Cross-platform voice AI assistant app |
| **React Native** | [`livekit-examples/voice-assistant-react-native`](https://github.com/livekit-examples/voice-assistant-react-native) | Native mobile app with React Native & Expo |
| **Android** | [`livekit-examples/agent-starter-android`](https://github.com/livekit-examples/agent-starter-android) | Native Android app with Kotlin & Jetpack Compose |
| **Web Embed** | [`livekit-examples/agent-starter-embed`](https://github.com/livekit-examples/agent-starter-embed) | Voice AI widget for any website |
| **Telephony** | [📚 Documentation](https://docs.livekit.io/agents/start/telephony/) | Add inbound or outbound calling to your agent |

For advanced customization, see the [complete frontend guide](https://docs.livekit.io/agents/start/frontend/).

## Tests and evals

This project includes a complete suite of evals, based on the LiveKit Agents [testing & evaluation framework](https://docs.livekit.io/agents/build/testing/). To run them, use `pytest`.

```console
uv run pytest
```

## Using this template repo for your own project

Once you've started your own project based on this repo, you should:

1. **Check in your `uv.lock`**: This file is currently untracked for the template, but you should commit it to your repository for reproducible builds and proper configuration management. (The same applies to `livekit.toml`, if you run your agents in LiveKit Cloud)

2. **Remove the git tracking test**: Delete the "Check files not tracked in git" step from `.github/workflows/tests.yml` since you'll now want this file to be tracked. These are just there for development purposes in the template repo itself.

3. **Add your own repository secrets**: You must [add secrets](https://docs.github.com/en/actions/how-tos/writing-workflows/choosing-what-your-workflow-does/using-secrets-in-github-actions) for `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET` so that the tests can run in CI.

## Deploying to production

This project is production-ready and includes a working `Dockerfile`. To deploy it to LiveKit Cloud or another environment, see the [deploying to production](https://docs.livekit.io/agents/ops/deployment/) guide.

## Self-hosted LiveKit

You can also self-host LiveKit instead of using LiveKit Cloud. See the [self-hosting](https://docs.livekit.io/home/self-hosting/) guide for more information. If you choose to self-host, you'll need to also use [model plugins](https://docs.livekit.io/agents/models/#plugins) instead of LiveKit Inference and will need to remove the [LiveKit Cloud noise cancellation](https://docs.livekit.io/home/cloud/noise-cancellation/) plugin.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
