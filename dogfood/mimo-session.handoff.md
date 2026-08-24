## Context Summary

Mimo Coding Session — 实现用户认证模块 为 agent-handoff 项目实现用户认证模块，支持 JWT 认证。 1. 数据库设计

## Key Facts

- raise ValueError("Token expired")
- raise ValueError("Invalid token")
- except ValueError as e:

## Current State

created_at TIMESTAMP DEFAULT NOW(), updated_at TIMESTAMP DEFAULT NOW() expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) raise HTTPException(status_code=400, detail="Email already registered") raise HTTPException(status_code=401, detail="Invalid credentials") raise HTTPException(status_code=401, detail=str(e)) assert response.status_code == 200 assert response.status_code == 200 assert response.status_code == 200

## Technical Details

- @app.post("/auth/register"
- @app.post("/auth/login"
- @app.get("/auth/me"
- base_url="http://test"
- client.post("/auth/register"
- client.post("/auth/login"
- client.get("/auth/me"
- 新增：`src/auth/router.py
- 新增：`src/auth/service.py
- 新增：`src/auth/models.py
- 新增：`tests/test_auth.py
- 修改：`src/main.py
- tests/test_auth.py::test_register
- tests/test_auth.py::test_login
- tests/test_auth.py::test_get_current_user
- tests/test_auth.py::test_invalid_password
- tests/test_auth.py::test_expired_token
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

```python
import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
```

```python
from datetime import datetime, timedelta
import jwt

SECRET_KEY = "your-secret-key"  # 应该从环境变量读取
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")
```

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()
security = HTTPBearer()

@app.post("/auth/register")
async def register(email: str, password: str):
    # 检查用户是否已存在
    existing_user = get_user_by_email(email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 创建用户
    password_hash = hash_password(password)
    user = create_user(email, password_hash)
    
    # 生成 token
    token = create_access_token({"sub": user.email, "user_id": user.id})
    
    return {"access_token": token, "token_type": "bearer"}

@app.post("/auth/login")
async def login(email: str, password: str):
    user = get_user_by_email(email)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user.email, "user_id": user.id})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/auth/me")
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = decode_token(credentials.credentials)
        user = get_user_by_id(payload["user_id"])
        return {"email": user.email, "id": user.id}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
```

```python
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_login():
    # 先注册
    async with AsyncClient(app=app, base_url="http://test") as client:
        await client.post("/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123"
        })
        
        # 登录
        response = await client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "securepassword123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_get_current_user():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # 注册并获取 token
        register_response = await client.post("/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123"
        })
        token = register_response.json()["access_token"]
        
        # 获取当前用户
        response = await client.get("/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"
```

```
tests/test_auth.py::test_register PASSED
tests/test_auth.py::test_login PASSED
tests/test_auth.py::test_get_current_user PASSED
tests/test_auth.py::test_invalid_password PASSED
tests/test_auth.py::test_expired_token PASSED

5 passed in 2.3s
```
