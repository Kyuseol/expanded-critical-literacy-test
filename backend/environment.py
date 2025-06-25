import os

# Set environment variables for development
os.environ["DATABASE_URL"] = "sqlite:///./literacy.db"
os.environ["DATABASE_CONNECT_ARGS"] = '{"check_same_thread": false}'  # SQLite-specific connection args
os.environ["SECRET_KEY"] = "b0a31c6b2ff642a989f3b9ff34e8d49fbf99c51f5d364a518b04649db6587aac"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "1440" 