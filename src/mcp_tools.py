TOOLS = [
    {
        "name": "get_calls_by_date_range",
        "description": "Get all Gong calls within a date range.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "from_date": {
                    "type": "string",
                    "description": "Start date in ISO format, for example 2026-05-01T00:00:00Z.",
                },
                "to_date": {
                    "type": "string",
                    "description": "End date in ISO format, for example 2026-05-31T23:59:59Z.",
                },
                "cursor": {
                    "type": "string",
                    "description": "Optional pagination cursor returned by Gong.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of calls to return.",
                    "minimum": 1,
                    "maximum": 100,
                    "default": 100,
                },
            },
            "required": ["from_date", "to_date"],
        },
    },
    {
        "name": "get_calls_by_ae",
        "description": "Get all calls by a specific Account Executive.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ae_name": {
                    "type": "string",
                    "description": "Account Executive name to match in Gong call metadata.",
                },
                "from_date": {"type": "string"},
                "to_date": {"type": "string"},
            },
            "required": ["ae_name", "from_date", "to_date"],
        },
    },
    {
        "name": "get_calls_by_board",
        "description": "Get all calls for a specific board.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "board_name": {
                    "type": "string",
                    "description": "Board name to match in Gong call metadata.",
                },
                "from_date": {"type": "string"},
                "to_date": {"type": "string"},
            },
            "required": ["board_name", "from_date", "to_date"],
        },
    },
    {
        "name": "get_call_transcript",
        "description": "Get the full transcript for a specific Gong call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "call_id": {
                    "type": "string",
                    "description": "Gong call ID.",
                }
            },
            "required": ["call_id"],
        },
    },
    {
        "name": "search_calls",
        "description": "Search calls by keyword, AE name, and/or board.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "from_date": {"type": "string"},
                "to_date": {"type": "string"},
                "search_term": {"type": "string"},
                "ae_name": {"type": "string"},
                "board_name": {"type": "string"},
            },
            "required": ["from_date", "to_date"],
        },
    },
]
