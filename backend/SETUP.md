# Backend quick setup

The [backend README](README.md) is the runbook for API setup, environment configuration, and Render deployment.

1. Use Python 3.11 and create a virtual environment in `backend/`.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy [`.env.example`](.env.example) to `.env` and set `GEMINI_API_KEY`.
4. Run `python run.py`, then check `http://localhost:5000/health`.
5. Run `python -m unittest -v test_faq_cache test_saved_chat` for the offline regressions.

For cache or account testing, follow the [Supabase setup](README.md#supabase-setup) and then the [frontend configuration](../frontend/README.md#account-configuration).
