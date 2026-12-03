# Mobile voice assistant prototype

An experimental voice application combining a Python LiveKit agent with a
React Native mobile interface and Gemini integrations.

## Project structure

- `friday_jarvis2/`: Python agent, prompts, tools, and service integrations.
- `app/`: React Native application and Android build files.
- `docs/LEGACY-README.md`: original setup and design notes, retained for context.

## Setup

Use a separate Python virtual environment and install `friday_jarvis2/requirements.txt`.
Configure your own LiveKit and model-provider credentials locally. Install the
frontend dependencies in `app/`, then follow that directory's scripts and
setup notes. External services, model access, and platform tooling are required;
the repository does not include working credentials.

## Verification status

The portfolio audit syntax-checked 8 Python files with no syntax errors.
That check does not verify dependency compatibility, frontend builds, voice calls,
model output, memory, email, or database integrations. End-to-end behavior remains
unverified. Some integration scripts can contact external services or send email;
review them before running and use test accounts.

This is a software prototype. It has no clinical validation and should not be
presented as a professional care service. Generated content and stored sessions
may be sensitive. Use explicit consent and protect local/service data.
