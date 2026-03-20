import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """测试导入是否正常"""
    try:
        logger.info("测试导入数据库模块...")
        from database import User, ChatHistory, init_db, create_default_user
        logger.info("数据库模块导入成功")
        
        logger.info("测试导入用户管理模块...")
        from user_management import User as PydanticUser
        logger.info("用户管理模块导入成功")
        
        logger.info("测试导入聊天模块...")
        from qwen3_chat import app
        logger.info("聊天模块导入成功")
        
        return True
    except Exception as e:
        logger.error(f"导入测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_models():
    """测试数据模型"""
    try:
        logger.info("测试数据模型...")
        from database import User, ChatHistory, UserRole
        
        # 测试用户模型
        user = User(
            id="test_user",
            name="测试用户",
            role=UserRole.USER,
            model="qwen3:8b"
        )
        logger.info(f"用户模型创建成功: {user.name}")
        
        # 测试对话历史模型
        history = ChatHistory(
            user_id="test_user",
            role="user",
            content="测试消息",
            message_type="HumanMessage"
        )
        logger.info(f"对话历史模型创建成功: {history.content}")
        
        return True
    except Exception as e:
        logger.error(f"数据模型测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    logger.info("开始数据库集成测试...")
    
    # 测试导入
    if not test_imports():
        logger.error("导入测试失败，停止测试")
        sys.exit(1)
    
    # 测试数据模型
    if not test_models():
        logger.error("数据模型测试失败，停止测试")
        sys.exit(1)
    
    logger.info("所有测试通过！")
    logger.info("注意：由于没有PostgreSQL数据库，无法测试实际的数据库连接")
    logger.info("请确保PostgreSQL已安装并配置正确的连接字符串")

if __name__ == "__main__":
    main()
