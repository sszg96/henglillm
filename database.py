from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from enum import Enum
import json
from config import DATABASE_URL

# 数据库基础类
Base = declarative_base()

# 用户权限枚举
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

# 用户模型
class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    role = Column(String, default=UserRole.USER)
    model = Column(String, default="qwen3:8b")
    created_at = Column(DateTime, default=datetime.now)
    
    # 关联对话历史
    chat_history = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")

# 对话历史模型
class ChatHistory(Base):
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    role = Column(String, nullable=False)  # "user", "assistant", "system"
    content = Column(Text, nullable=False)
    message_type = Column(String, nullable=False)  # "HumanMessage", "AIMessage", "SystemMessage"
    created_at = Column(DateTime, default=datetime.now)
    
    # 关联用户
    user = relationship("User", back_populates="chat_history")

# 创建数据库引擎
engine = create_engine(DATABASE_URL)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建所有表
def init_db():
    Base.metadata.create_all(bind=engine)

# 获取数据库会话
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 初始化默认管理员用户
def create_default_user():
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.id == "default").first()
        if not existing_user:
            default_user = User(
                id="default",
                name="sszg",
                role=UserRole.ADMIN,
                model="qwen3:8b"
            )
            db.add(default_user)
            db.commit()
            print("默认管理员用户创建成功")
        else:
            print("默认管理员用户已存在")
    except Exception as e:
        db.rollback()
        print(f"创建默认用户失败: {e}")
    finally:
        db.close()
