# NutriBot — OpenAI API edition

The original Streamlit UI, local CSV datasets, and query routing are retained. OpenAI replaces Ollama for AI-generated responses. Internet and an API key with model access and sufficient quota are required for these responses. Dataset lookups remain local. Questions, recent chat history and any supplied food context are sent to the API on AI requests; the complete CSV is not uploaded.

## Setup (Windows PowerShell in VS Code)
1. Open this folder in VS Code. Install Python if needed.
2. Run `python -m venv .venv`.
3. Run ` .\.venv\Scripts\python.exe -m pip install -r requirements.txt` (omit the leading space).
4. Create an API key at https://platform.openai.com/api-keys and configure API billing at https://platform.openai.com/settings/organization/billing/overview if needed.
5. Copy `.env.example` to `.env`, and replace the placeholder with your own key. Keep the key private.
6. Run ` .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501`.
7. Open http://localhost:8501 and ask “Hello, what can you do?” to test the API. “Highest protein foods” tests the dataset.

API key configured in the sidebar only confirms that the key is present, not that authentication or billing has succeeded. You can select another supported model in `.env`. Never commit `.env` or share the key.
