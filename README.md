# City Trivia Agent - Railway Deployment

LangGraph-powered city trivia service with geographic routing and multi-model orchestration.

## Architecture

```
FastAPI Endpoint → LangGraph Agent → Conditional Routing
                                    ↓
                      Latin America? → Spanish (gpt-4o)
                      Other?         → English (gpt-4o-mini)
```

## Files

- `agent.py` - LangGraph core logic (state machine, nodes, routing)
- `main.py` - FastAPI interface (HTTP endpoints)
- `requirements.txt` - Python dependencies
- `Procfile` - Railway startup command
- `.gitignore` - Exclude files from deployment

## Railway Deployment

### 1. Create New Project
1. Go to [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Connect your GitHub account and select this repository

### 2. Set Environment Variable
In Railway dashboard → Variables:
```
OPENAI_API_KEY=sk-your-key-here
```

### 3. Deploy
Railway auto-detects Python and:
- Installs from `requirements.txt`
- Runs command from `Procfile`
- Assigns a public URL

## Local Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY=sk-your-key-here

# Run locally
python main.py
```

Visit: `http://localhost:8000/docs` for interactive API docs

## API Usage

### Health Check
```bash
curl https://your-app.railway.app/health
```

### Get Trivia
```bash
curl -X POST https://your-app.railway.app/trivia \
  -H "Content-Type: application/json" \
  -d '{"city": "Buenos Aires"}'
```

**Response:**
```json
{
  "city": "Buenos Aires",
  "continent": "South America",
  "is_latin_america": true,
  "trivia_fact": "Buenos Aires tiene más de 300 teatros...",
  "model_used": "gpt-4o",
  "language": "Spanish"
}
```

### Python Client Example
```python
import requests

url = "https://your-app.railway.app/trivia"
response = requests.post(url, json={"city": "Tokyo"})
print(response.json())
```

## LangGraph Concepts Demonstrated

1. **State Management**: `AgentState` TypedDict tracks data flow
2. **Conditional Edges**: `route_by_geography()` makes graph-level routing decisions
3. **Multi-Model Orchestration**: Different LLMs for different contexts
4. **Graph Compilation**: Workflow built once, invoked many times

## Troubleshooting

- **503 errors**: Check Railway logs, ensure `OPENAI_API_KEY` is set
- **Timeout**: LangGraph invocation takes ~3-5s, Railway default timeout is 60s
- **Rate limits**: OpenAI API limits apply, add error handling if needed
