from database import init_db, create_default_user, engine, Base, User, ChatHistory
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    try:
        logger.info("开始初始化数据库...")
        
        # 创建所有表
        logger.info("创建数据库表...")
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功")
        
        # 创建默认用户
        logger.info("创建默认用户...")
        create_default_user()
        
        logger.info("数据库初始化完成！")
        
        # 显示数据库信息
        from database import SessionLocal
        db = SessionLocal()
        try:
            user_count = db.query(User).count()
            history_count = db.query(ChatHistory).count()
            logger.info(f"当前用户数量: {user_count}")
            logger.info(f"当前对话历史数量: {history_count}")
            
            # 显示所有用户
            users = db.query(User).all()
            logger.info("用户列表:")
            for user in users:
                logger.info(f"  - ID: {user.id}, 姓名: {user.name}, 角色: {user.role}, 模型: {user.model}")
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise

if __name__ == "__main__":
    main()
