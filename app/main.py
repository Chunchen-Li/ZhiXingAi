
"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.utils.logger import app_logger
from app.core.checkpointer import checkpointer_lifespan
from app.core.store import store_lifespan
from app.mcp_core.client import MCPClientManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    app_logger.info("🚀 启动应用...")
    
    async with checkpointer_lifespan():
        async with store_lifespan():
            # 初始化 MCP 服务
            mcp = await MCPClientManager.get_instance()
            await mcp.initialize(
                servers=["weather", "search", "amap", "12306-mcp", "VariFlight-Aviation", "aigohotel-mcp"]
            )
            app_logger.info("✅ MCP 服务初始化成功")
            
            yield
            
            await mcp.close()
    
    app_logger.info("🛑 关闭应用...")


app = FastAPI(title="旅行规划系统", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"]
)


@app.get("/")
async def root():
    return {"service": "Travel Planner", "docs": "/docs"}