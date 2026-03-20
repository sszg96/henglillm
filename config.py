# 数据库配置
DATABASE_URL = "postgresql://postgres:password@localhost:5432/llm_db"

# 如果需要使用其他数据库，可以修改上面的连接字符串：
# PostgreSQL: postgresql://用户名:密码@主机:端口/数据库名
# MySQL: mysql://用户名:密码@主机:端口/数据库名
# SQLite: sqlite:///数据库文件路径

# Ollama配置
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_DEFAULT_MODEL = "qwen3:8b"

# API配置
API_HOST = "0.0.0.0"
API_PORT = 8002
API_RELOAD = True
