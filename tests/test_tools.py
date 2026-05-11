import pytest

from app.tools import run_tool


@pytest.mark.asyncio
async def test_create_support_ticket():
    result = await run_tool("create_support_ticket", {
        "title": "Audio issue",
        "description": "User reported low volume",
        "priority": "medium",
    })
    assert result["status"] == "created"
    assert result["priority"] == "medium"
