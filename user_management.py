from fastapi import HTTPException, APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
import uuid
from database import get_db, User as DBUser, ChatHistory, UserRole as DBUserRole

# 用户权限枚举
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

# 用户数据模型
class User(BaseModel):
    id: str
    name: str
    role: UserRole = UserRole.USER
    model: str = "qwen3:8b"
    created_at: str = "2026-03-18"

# 用户创建请求模型
class UserCreateRequest(BaseModel):
    name: str
    role: UserRole = UserRole.USER
    model: str = "qwen3:8b"

# 用户更新请求模型
class UserUpdateRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None
    model: Optional[str] = None

# 创建路由器
router = APIRouter(prefix="/users", tags=["user_management"])

def db_user_to_pydantic(db_user: DBUser) -> User:
    """将数据库用户模型转换为Pydantic模型"""
    return User(
        id=db_user.id,
        name=db_user.name,
        role=db_user.role,
        model=db_user.model,
        created_at=db_user.created_at.strftime("%Y-%m-%d") if db_user.created_at else "2026-03-18"
    )

# 用户管理端点
@router.post("/")
async def create_user(request: UserCreateRequest):
    """创建新用户"""
    db = next(get_db())
    try:
        user_id = str(uuid.uuid4())
        new_user = DBUser(
            id=user_id,
            name=request.name,
            role=request.role.value,
            model=request.model
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {
            "message": "用户创建成功",
            "user": db_user_to_pydantic(new_user)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")
    finally:
        db.close()

@router.get("/")
async def get_users():
    """获取所有用户列表"""
    db = next(get_db())
    try:
        users_list = db.query(DBUser).all()
        return {
            "total_users": len(users_list),
            "users": [db_user_to_pydantic(user) for user in users_list]
        }
    finally:
        db.close()

@router.get("/{user_id}")
async def get_user(user_id: str):
    """获取指定用户详情"""
    db = next(get_db())
    try:
        user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return db_user_to_pydantic(user)
    finally:
        db.close()

@router.put("/{user_id}")
async def update_user(user_id: str, request: UserUpdateRequest):
    """更新用户信息"""
    db = next(get_db())
    try:
        user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        if request.name:
            user.name = request.name
        if request.role:
            user.role = request.role.value
        if request.model:
            user.model = request.model
        
        db.commit()
        db.refresh(user)
        
        return {
            "message": "用户信息更新成功",
            "user": db_user_to_pydantic(user)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新用户失败: {str(e)}")
    finally:
        db.close()

@router.delete("/{user_id}")
async def delete_user(user_id: str):
    """删除用户"""
    if user_id == "default":
        raise HTTPException(status_code=400, detail="默认用户不能删除")
    
    db = next(get_db())
    try:
        user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        db.delete(user)
        db.commit()
        
        return {
            "message": "用户删除成功"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除用户失败: {str(e)}")
    finally:
        db.close()
