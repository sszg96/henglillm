from fastapi import FastAPI, HTTPException
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from pydantic import BaseModel
from typing import Optional, List

import uvicorn
import logging

# 导入用户管理模块
from user_management import router as user_router, UserRole, User
from database import get_db, User as DBUser, ChatHistory, init_db, create_default_user

#设置日志等级
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="大模型对话API",
    description="使用LangChain提供大模型对话功能",
    version="1.0.0"
)

# 注册用户管理路由器
app.include_router(user_router)

# 聊天请求模型
class ChatRequest(BaseModel):
    message: str
    user_id: str = "default"
    model: Optional[str] = None


@app.post("/chat")
async def chat(request: ChatRequest):
    """与大模型对话"""
    db = next(get_db())
    try:
        # 检查用户是否存在
        user = db.query(DBUser).filter(DBUser.id == request.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 确定使用的模型
        model_name = request.model or user.model
        
        # 获取用户的对话历史
        chat_history_records = db.query(ChatHistory).filter(
            ChatHistory.user_id == request.user_id
        ).order_by(ChatHistory.created_at).all()
        
        # 将数据库记录转换为LangChain消息对象
        messages = [
            SystemMessage(content="你是一个友好的AI助手，回答简洁明了。")
        ]
        
        for record in chat_history_records:
            if record.message_type == "HumanMessage":
                messages.append(HumanMessage(content=record.content))
            elif record.message_type == "AIMessage":
                messages.append(AIMessage(content=record.content))
            elif record.message_type == "SystemMessage":
                messages.append(SystemMessage(content=record.content))
        
        # 添加用户当前问题
        messages.append(HumanMessage(content=request.message))

        # 动态创建模型实例
        llm = ChatOllama(
            model=model_name,
            temperature=0.7,
            callbacks=[StreamingStdOutCallbackHandler()],
            base_url="http://localhost:11434"
        )
        
        # 调用模型并获取响应
        print(f"AI ({model_name}): ", end="", flush=True)
        response = llm.invoke(messages)

        # 保存用户的对话历史到数据库
        user_message = ChatHistory(
            user_id=request.user_id,
            role="user",
            content=request.message,
            message_type="HumanMessage"
        )
        assistant_message = ChatHistory(
            user_id=request.user_id,
            role="assistant",
            content=response.content,
            message_type="AIMessage"
        )
        db.add(user_message)
        db.add(assistant_message)
        db.commit()

        # 返回响应
        return {
            "response": response.content,
            "user_id": request.user_id,
            "model": model_name
        }
    except Exception as e:
        db.rollback()
        print(f"\n调用模型出错: {e}")
        print("请检查：1.Ollama 是否启动 2.模型名是否正确 3.网络是否正常")
        return {
            "error": str(e),
            "user_id": request.user_id,
            "model": request.model or "qwen3:8b"
        }
    finally:
        db.close()


@app.get("/chat_history/{user_id}")
async def get_chat_history(user_id: str = "default"):
    """获取指定用户的历史聊天记录"""
    db = next(get_db())
    try:
        # 检查用户是否存在
        user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 获取用户的对话历史
        chat_history_records = db.query(ChatHistory).filter(
            ChatHistory.user_id == user_id
        ).order_by(ChatHistory.created_at).all()
        
        # 将数据库记录转换为字典格式
        history = []
        for record in chat_history_records:
            history.append({
                "role": record.role,
                "content": record.content,
                "type": record.message_type,
                "created_at": record.created_at.strftime("%Y-%m-%d %H:%M:%S") if record.created_at else None
            })
        
        return {
            "user_id": user_id,
            "user_name": user.name,
            "model": user.model,
            "total_messages": len(history),
            "chat_history": history
        }
    finally:
        db.close()

if __name__ == "__main__":
    logger.info("启动FastAPI应用...")
    try:
        # 初始化数据库
        logger.info("初始化数据库...")
        init_db()
        logger.info("数据库初始化完成")
        
        # 创建默认用户
        logger.info("创建默认用户...")
        create_default_user()
        
        uvicorn.run(
            "qwen3_chat:app",
            host="0.0.0.0",
            port=8002,  # 改用8002端口
            reload=True
        )
    except Exception as e:
        logger.error(f"启动失败: {str(e)}")
        raise