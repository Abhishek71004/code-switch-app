# CodeSwitch AI Deployment Guide

## Status

Deployment configuration is prepared but the application is **not deployed**. No GitHub, Render, or Vercel account was accessed and no public URL has been created. A private GitHub repository is recommended; do not make the source public without deciding to do so.

## Architecture

- **Frontend:** React/Vite static site on Vercel.
- **Backend:** FastAPI on a Render Web Service.
- **Translation:** Gemini API from the backend only. The key must be entered as `GEMINI_API_KEY` in Render's environment settings.
- **Language model:** The bundled 18 KB Joblib classifier, loaded from `ml/models/language_model.joblib`. Its path is relative to the project root, so it remains available when Render uses `backend` as its service root.
- **History:** The hosted frontend uses browser-local storage (last 100 translations). Render server-side history is disabled, preventing one visitor from seeing another visitor's records. Local development can continue to use SQLite.
- **CORS:** Render allows only the frontend origin entered in `CORS_ORIGINS`.

## Free-tier fit and limitations

Render's documented Free web service has 0.1 CPU and 512 MB RAM. The classifier file is 18,180 bytes. On this local Windows environment, the complete backend process after loading the trained model measured about 175 MiB working set. That is a local estimate, not a Render measurement; Linux runtime memory can differ. The classifier does not download or train a Transformer. It should fit the free memory limit based on the local measurement, but verify Render's actual memory graph after deployment. Low CPU can make concurrent requests slow.

Free Render services spin down after 15 minutes without traffic and can take about a minute to wake. Their filesystem is ephemeral, so the hosted service intentionally does not store history in SQLite. Free services can also be suspended if included monthly usage limits are exceeded. Render labels its free instances for testing/hobby projects, not production.

Vercel's Hobby plan is intended for personal, non-commercial projects and is subject to its usage limits and terms. Gemini usage may be free within Google's current quota or may require billing, depending on the account and usage. Keep provider quotas enabled and do not enable paid billing without reviewing the account's controls first. This guide creates no paid resources.

## Before deployment: create a private GitHub repository

The workspace currently has no Git repository metadata, so its Git history cannot be checked for previously committed secrets. The `.gitignore` excludes environment files, databases, virtual environments, caches, and node modules while retaining the small trained model artifact.

1. In GitHub, create a **private** empty repository. Do not select a public visibility option.
2. In a VS Code terminal opened at the project root, initialize Git and stage files:

   ```powershell
   git init
   git add .
   git status --short
   git diff --cached --name-only
   ```

3. Confirm `.env`, databases, `node_modules`, and `.venv` are absent from the staged list. Check the environment examples contain placeholders only. If a key has ever been committed or shared, revoke it and create a replacement.
4. Commit and push to the private repository:

   ```powershell
   git commit -m "Prepare CodeSwitch AI deployment"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-PRIVATE-REPO.git
   git push -u origin main
   ```

   Replace the remote URL with the private repository you created. GitHub may ask you to authenticate. Do not push until the staged-file review is complete.

## Deploy the backend to Render

The repository includes [`render.yaml`](./render.yaml). It specifies the `backend` root, Python 3.12.10, the production-only dependency list, Uvicorn's dynamic `$PORT`, a health check, disabled server-side history, and modest per-IP/application-wide request limits. The classifier artifact is pinned to scikit-learn 1.7.1, the exact version used to train it.

1. Sign in to Render and choose **New → Blueprint**; connect the private GitHub repository.
2. Review the Blueprint changes. Select the **Free** plan; do not upgrade or add paid services.
3. When prompted, set `GEMINI_API_KEY` to a valid key in Render's dashboard (never in GitHub or Vercel).
4. Initially set `CORS_ORIGINS` to `http://localhost:5173`. Once Vercel creates the frontend URL, replace this with that exact HTTPS origin (no trailing slash).
5. Deploy. Wait for `/api/health` to pass. Record the Render URL, for example `https://<service-name>.onrender.com`; this is an example format, not a deployed URL.
6. Verify `https://<service-name>.onrender.com/api/health`, `/api/detect` and `/api/models`. The model response should report `trained-model`, not the dictionary fallback. Do not call `/api/translate` until the key is configured; any live provider test may consume quota.

Environment values are defined in the Blueprint. The non-secret values include `GEMINI_MODEL`, `TRANSLATION_HISTORY_ENABLED`, `TRANSLATION_RATE_LIMIT_PER_MINUTE`, `MAX_DAILY_TRANSLATIONS`, `MAX_INPUT_LENGTH`, and `PYTHON_VERSION`. Never set a Gemini credential as a `VITE_*` variable.

## Deploy the frontend to Vercel

1. Sign in to Vercel and import the same private GitHub repository. The Vercel Hobby plan is free within its included limits; check the current plan terms and eligibility for your use.
2. Set **Root Directory** to `frontend` and framework preset to **Vite**. The build command is `npm run build`; output is `dist`. The included [`frontend/vercel.json`](./frontend/vercel.json) provides SPA fallback routing.
3. Add production environment variables:
   - `VITE_API_BASE_URL=https://<service-name>.onrender.com` (your actual Render URL)
   - `VITE_HISTORY_MODE=local`
4. Deploy and record the real Vercel URL.
5. Update Render's `CORS_ORIGINS` to exactly `https://<your-project>.vercel.app` (or your chosen custom domain), then redeploy/restart the backend.
6. Redeploy Vercel if its environment variables changed. Do not add a Gemini key to Vercel.

## Post-deployment verification checklist

- Open the Vercel frontend and refresh the page.
- In the browser, translate a short English/Hindi/Bengali code-switched example after confirming the Gemini key and quota. This is a real provider request and may consume quota.
- Confirm token labels, target language selection, and language distribution render.
- Confirm History stores/removes entries in the current browser and does not appear through the backend `/api/history` endpoint.
- Open Analytics and verify it reports actual evaluation data or “Not evaluated yet”; do not report the small development-set metrics as benchmark results.
- Test an invalid input and a provider failure; ensure the UI presents the response without exposing secrets.
- Test on a mobile viewport and refresh the hosted URL.
- Verify `/api/models` reports the trained model and `trained-model`.
- Check the Render and Vercel usage dashboards before enabling any billing.

## Limits, privacy, and common issues

- The in-memory IP limiter allows 10 translation requests per IP per minute; the application-wide cap defaults to 200 attempts per UTC day. Both are process-local and reset when Render restarts. They reduce casual abuse but are not a durable quota/authentication system; use shared storage and stronger abuse controls before a larger public launch.
- Gemini receives the text and language metadata for translation. Do not submit confidential or sensitive text. Browser-local history is on that browser/device and is not synchronized.
- HTTP 404 from translation: verify that `GEMINI_MODEL` exists and is enabled for the key.
- HTTP 401/403: replace the invalid key in Render settings; never paste it into chat or source.
- HTTP 429: provider quota/rate limit; wait or inspect provider quota. The app also returns 429 when its local request limits are reached.
- HTTP 5xx/cold start: wait for the Render free instance to wake and retry. Free services may be slow or temporarily unavailable.
- Browser CORS error: set Render `CORS_ORIGINS` to the exact Vercel origin and redeploy.
- Model fallback: inspect `/api/models` and Render deploy logs; ensure `ml/models/language_model.joblib` and its `.json` metadata are committed.
- SQLite persistence: local SQLite remains available for development. It is not used for hosted visitor history because Render Free storage is ephemeral.

## Updates and costs

Push approved changes to the private repository; connected Vercel and Render services can deploy from the selected branch. Re-check environment variables and public smoke tests after each deployment. Current estimate is **$0 for the selected free hosting tiers within their included limits**; Gemini may incur usage charges outside its applicable free quota. No custom domain, persistent disk, database, or paid hosting plan is provisioned by this configuration.

## Official references

- [Render free services and limitations](https://render.com/docs/free)
- [Render Python version configuration](https://render.com/docs/python-version)
- [Render Blueprint specification](https://render.com/docs/blueprint-spec)
- [Vercel Vite framework guide](https://vercel.com/docs/frameworks/frontend/vite)
- [Gemini API model catalog](https://ai.google.dev/gemini-api/docs/models)
