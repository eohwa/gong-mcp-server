import json
import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from src.gong_client import GongClient
from src.mcp_tools import TOOLS

load_dotenv()

app = FastAPI(title="Gong MCP Server", version="0.1.0")


class ToolCallRequest(BaseModel):
    tool: str
    params: Dict[str, Any] = Field(default_factory=dict)


class MCPRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: Optional[Any] = None
    method: str
    params: Dict[str, Any] = Field(default_factory=dict)


def get_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise HTTPException(status_code=500, detail=f"Missing required environment variable: {name}")
    return value


def get_gong_client() -> GongClient:
    return GongClient(
        access_key=get_env("GONG_ACCESS_KEY"),
        secret=get_env("GONG_SECRET"),
        workspace_id=get_env("GONG_WORKSPACE_ID"),
    )


def verify_api_key(authorization: Optional[str] = Header(None)) -> None:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")

    expected = f"Bearer {get_env('MCP_API_KEY')}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
async def health_check() -> Dict[str, str]:
    return {"status": "ok", "service": "gong-mcp-server"}


@app.get("/tools")
async def list_tools(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    verify_api_key(authorization)
    return {"tools": TOOLS}


@app.post("/call_tool")
async def call_tool(
    request: ToolCallRequest,
    authorization: Optional[str] = Header(None),
) -> Dict[str, Any]:
    verify_api_key(authorization)
    result = await execute_tool(request.tool, request.params)
    return {"success": True, "result": result}


@app.post("/mcp")
async def mcp_endpoint(
    request: Request,
    authorization: Optional[str] = Header(None),
) -> Dict[str, Any]:
    verify_api_key(authorization)
    payload = MCPRequest.model_validate(await request.json())

    try:
        if payload.method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "gong-mcp-server", "version": "0.1.0"},
                "capabilities": {"tools": {}},
            }
        elif payload.method == "tools/list":
            result = {"tools": TOOLS}
        elif payload.method == "tools/call":
            tool_name = payload.params.get("name")
            arguments = payload.params.get("arguments", {})
            result = {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(await execute_tool(tool_name, arguments), default=str),
                    }
                ]
            }
        else:
            return json_rpc_error(payload.id, -32601, f"Method not found: {payload.method}")

        return {"jsonrpc": "2.0", "id": payload.id, "result": result}
    except HTTPException as exc:
        return json_rpc_error(payload.id, exc.status_code, str(exc.detail))
    except Exception as exc:
        return json_rpc_error(payload.id, -32000, str(exc))


async def execute_tool(tool_name: Optional[str], params: Dict[str, Any]) -> Any:
    if not tool_name:
        raise HTTPException(status_code=400, detail="Missing tool name")

    gong_client = get_gong_client()

    if tool_name == "get_calls_by_date_range":
        return await gong_client.get_calls(
            from_date=params["from_date"],
            to_date=params["to_date"],
            cursor=params.get("cursor"),
            limit=params.get("limit", 100),
        )

    if tool_name == "get_calls_by_ae":
        return await gong_client.search_calls(
            from_date=params["from_date"],
            to_date=params["to_date"],
            ae_name=params["ae_name"],
        )

    if tool_name == "get_calls_by_board":
        return await gong_client.search_calls(
            from_date=params["from_date"],
            to_date=params["to_date"],
            board_name=params["board_name"],
        )

    if tool_name == "get_call_transcript":
        return await gong_client.get_call_transcript(params["call_id"])

    if tool_name == "search_calls":
        return await gong_client.search_calls(
            from_date=params["from_date"],
            to_date=params["to_date"],
            search_term=params.get("search_term"),
            ae_name=params.get("ae_name"),
            board_name=params.get("board_name"),
        )

    raise HTTPException(status_code=400, detail=f"Unknown tool: {tool_name}")


def json_rpc_error(request_id: Optional[Any], code: int, message: str) -> Dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": code, "message": message},
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
