# Gong MCP Server

Secure FastAPI MCP-style server for querying Gong calls and transcripts from Claude Cowork.

## Features

- Query Gong calls by date range
- Filter calls by Account Executive name
- Filter calls by board name
- Fetch full call transcripts
- Search call metadata
- Protect all tool endpoints with a bearer API key

## Endpoints

- `GET /health` public health check
- `GET /tools` authenticated tool list
- `POST /call_tool` authenticated simple tool call endpoint
- `POST /mcp` authenticated JSON-RPC MCP endpoint supporting `initialize`, `tools/list`, and `tools/call`

All authenticated requests must include:

```http
Authorization: Bearer <MCP_API_KEY>
```

## Local Development

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Visit `http://localhost:8000/health` to verify the server is running.

## Vercel Environment Variables

Add these variables in Vercel for production, preview, and development as needed:

- `GONG_ACCESS_KEY`
- `GONG_SECRET`
- `GONG_WORKSPACE_ID`
- `MCP_API_KEY`

Generate `MCP_API_KEY` as a long random secret and only share it with Claude Cowork's connector configuration.

## Claude Cowork Configuration

Use the deployed Vercel URL plus the MCP endpoint:

```text
https://<your-vercel-domain>/mcp
```

Configure authentication as a bearer token using the same `MCP_API_KEY` value stored in Vercel.

## Example MCP Tool Call

```bash
curl -X POST "https://<your-vercel-domain>/mcp" \
  -H "Authorization: Bearer $MCP_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'
```
