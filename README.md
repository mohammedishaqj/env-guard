# env-guard

A zero-dependency `.env` validator and secret scanner for local development and CI/CD pipelines.

## Why?
- Catch missing or empty environment variables **before** deploying.
- Keep `.env.example` in sync with `.env` automatically.
- Prevent accidentally committing API keys, tokens, or private keys.

## Usage

```bash
# 1. Validate .env against .env.example
python3 env_guard.py check

# 2. Generate .env.example from .env (strips values, keeps keys & comments)
python3 env_guard.py init

# 3. Scan a repository for hardcoded secrets
python3 env_guard.py scan .
```

## Run Tests

```bash
python3 -m unittest discover -v
```
