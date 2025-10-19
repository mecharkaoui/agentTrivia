# Railway Deployment Checklist

## Pre-Deployment (Local Testing)

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Set OpenAI key: `export OPENAI_API_KEY=sk-your-key-here`
- [ ] Run test script: `python test_local.py`
- [ ] Start FastAPI locally: `python main.py`
- [ ] Test health endpoint: `curl http://localhost:8000/health`
- [ ] Test trivia endpoint: `curl -X POST http://localhost:8000/trivia -H "Content-Type: application/json" -d '{"city": "Lima"}'`
- [ ] Visit interactive docs: `http://localhost:8000/docs`

## Railway Setup

- [ ] Create Railway account at railway.app
- [ ] Create new project
- [ ] Option 1: Deploy from GitHub
  - [ ] Push code to GitHub repo
  - [ ] Connect repo to Railway
- [ ] Option 2: Deploy from CLI
  - [ ] Install Railway CLI: `npm install -g @railway/cli`
  - [ ] Login: `railway login`
  - [ ] Init: `railway init`
  - [ ] Deploy: `railway up`

## Environment Configuration

- [ ] In Railway dashboard → Variables tab
- [ ] Add: `OPENAI_API_KEY` = `sk-your-actual-key-here`
- [ ] Railway will auto-restart with new variable

## Post-Deployment Testing

- [ ] Wait for build to complete (check Deployments tab)
- [ ] Note your Railway URL (e.g., `https://your-app.railway.app`)
- [ ] Test health: `curl https://your-app.railway.app/health`
- [ ] Test trivia: `curl -X POST https://your-app.railway.app/trivia -H "Content-Type: application/json" -d '{"city": "Barcelona"}'`
- [ ] Visit docs: `https://your-app.railway.app/docs`

## Troubleshooting

### Build Fails
- Check Railway logs for errors
- Verify `requirements.txt` has correct versions
- Ensure Python 3.10+ is being used

### 503 Service Unavailable
- Check that `OPENAI_API_KEY` is set in Railway variables
- Check deployment logs for startup errors
- Verify `Procfile` command is correct

### API Errors
- Check Railway logs (Deployments → View Logs)
- Verify OpenAI API key is valid
- Check OpenAI account has credits

### Slow Response
- First request after idle may be slow (Railway scales to zero)
- LangGraph invocation takes 3-5 seconds normally
- Consider upgrading Railway plan for always-on service

## Files to Upload

✅ Include:
- agent.py
- main.py
- requirements.txt
- Procfile
- README.md

❌ Exclude (use .gitignore):
- .env (use Railway variables instead)
- __pycache__/
- venv/
- .DS_Store
- *.pyc

## Railway-Specific Notes

- Railway binds port via `$PORT` environment variable (handled in Procfile)
- Free tier has 500 hours/month, then sleeps after inactivity
- Logs available in dashboard under Deployments
- Can set up custom domain in Settings
- Auto-deploys on git push if connected to GitHub
