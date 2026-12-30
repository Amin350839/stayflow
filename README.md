# StayFlow
A booking webhook that schedules the cleaning and drafts the guest's check-in message.
Demo project built with AI assistance: not connected to real booking channels, not used in production.

## Run
    pip install -r requirements.txt
    export WEBHOOK_SECRET=change-me
    uvicorn app.main:app --reload     # API docs at /docs
    python -m pytest -q

Without Supabase/OpenAI keys it uses in-memory storage and a template message.

## Next steps
1. Create a Supabase project, run schema.sql, set SUPABASE_URL and SUPABASE_SERVICE_KEY.
2. Add OPENAI_API_KEY and check the drafts in en/fr/ar.
3. Deploy the Dockerfile and set the env vars.

## Not done yet
Retries/queue for failed events, out-of-order events, multi-tenancy, sending messages, AWS serverless.
