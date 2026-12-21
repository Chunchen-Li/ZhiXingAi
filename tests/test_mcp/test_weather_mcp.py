"""通过进程内 MCP 客户端测试高德天气预报。"""
import asyncio
import json

import pytest
from fastmcp import Client

from app.mcp_core.servers.weather_server import mcp


@pytest.mark.asyncio
async def test():
    # 直接连接本进程中的 MCP 服务，无需单独启动 weather_server.py。
    async with Client(mcp) as client:
        for city, adcode in [("西安", "610100"), ("北京", "110000")]:
            print(f"=== 测试{city}天气 (adcode: {adcode}) ===")
            result = await client.call_tool(
                "get_weather_forecast", {"city_adcode": adcode}
            )
            forecast = json.loads(result.data)
            assert "error" not in forecast, forecast
            assert forecast["adcode"] == adcode
            assert forecast["casts"], f"{city}没有返回天气预报"
            print(result.data)


if __name__ == "__main__":
    asyncio.run(test())
