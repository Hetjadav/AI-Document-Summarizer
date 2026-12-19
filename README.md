# Document Summarizer

1. Keep your existing `.streamlit/secrets.toml` with `DATABASE_URL` set to your Supabase session-pooler URI. Never upload it. Rotate any previously exposed password.
2. Use the existing Supabase `public.users` table (id, username, password_hash, trials_used).
3. Run `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`.
4. Test registration, login, summarization, remaining trials, logout, and login again.
5. For free hosting, push app.py, requirements.txt and .gitignore to GitHub; configure DATABASE_URL in Streamlit Community Cloud app Secrets.

No documents, summaries or keywords are saved in the database. Summary remains temporarily in session memory. T5-Base may exceed free-tier memory. Starter login is not hardened for public production use.
