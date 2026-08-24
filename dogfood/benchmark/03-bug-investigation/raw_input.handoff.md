# Bug Report: 预订系统超售问题

## 问题描述

用户报告在高并发场景下，同一个凳子可能被多个用户同时预订，导致超售。

## 复现步骤

1. 两个用户同时打开同一商家的预订页面
2. 选择同一个日期/时间
3. 同时点击"确认预订"
4. 两个预订都成功，但实际只有一个凳子可用

## 相关代码

### 预订创建逻辑

```python
async def create_reservation(user_id: int, venue_id: int, stool_count: int, date: date, time: time):
    # 检查可用性
    available = await check_availability(venue_id, stool_count, date, time)
    if not available:
        raise HTTPException(status_code=400, detail="Not enough stools available")

    # 创建预订
    reservation = await db.reservations.insert({
        "user_id": user_id,
        "venue_id": venue_id,
        "stool_count": stool_count,
        "date": date,
        "time": time,
        "status": "pending"
    })

    return reservation
```

### 可用性检查

```python
async def check_availability(venue_id: int, stool_count: int, date: date, time: time):
    # 查询已预订数量
    result = await db.execute("""
        SELECT COALESCE(SUM(stool_count), 0) as booked
        FROM reservations
        WHERE venue_id = $1 AND date = $2 AND time = $3 AND status != 'cancelled'
    """, venue_id, date, time)

    booked = result[0]['booked']

    # 查询总凳子数
    venue = await db.venues.find_one(venue_id)
    total = venue['stool_count']

    return (total - booked) >= stool_count
```

### 数据库表

```sql
CREATE TABLE reservations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    venue_id INTEGER REFERENCES venues(id),
    stool_count INTEGER NOT NULL,
    date DATE NOT NULL,
    time TIME NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(venue_id, date, time, user_id)
);

CREATE TABLE venues (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    stool_count INTEGER NOT NULL DEFAULT 10,
    -- ... other fields
);
```

## 日志

```
2024-03-15 10:30:01 [INFO] User 123 creating reservation for venue 456, 2 stools, 2024-03-20 19:00
2024-03-15 10:30:01 [INFO] User 789 creating reservation for venue 456, 2 stools, 2024-03-20 19:00
2024-03-15 10:30:01 [INFO] Availability check: 8 available, 2 requested → OK (User 123)
2024-03-15 10:30:01 [INFO] Availability check: 8 available, 2 requested → OK (User 789)
2024-03-15 10:30:02 [INFO] Reservation 1001 created for user 123
2024-03-15 10:30:02 [INFO] Reservation 1002 created for user 789
2024-03-15 10:30:02 [WARN] Venue 456 now has -2 stools available (overbooked!)
```

## 尝试过的修复

### 尝试 1: 添加唯一约束

```sql
ALTER TABLE reservations ADD UNIQUE(venue_id, date, time, user_id);
```

**结果:** 失败 — 同一用户不能预订多次，但不同用户可以同时预订。

### 尝试 2: 使用 SELECT FOR UPDATE

```python
async def check_availability_with_lock(venue_id: int, stool_count: int, date: date, time: time):
    result = await db.execute("""
        SELECT COALESCE(SUM(stool_count), 0) as booked
        FROM reservations
        WHERE venue_id = $1 AND date = $2 AND time = $3 AND status != 'cancelled'
        FOR UPDATE
    """, venue_id, date, time)
    # ... 同样的检查逻辑
```

**结果:** 仍然失败 — FOR UPDATE 锁的是行，不是范围。

## 环境

- Python 3.12
- FastAPI 0.109
- PostgreSQL 15
- asyncpg (connection pool, min=5, max=20)

## 期望

请分析根本原因，并提供一个可靠的修复方案。需要考虑：
1. 数据一致性
2. 并发性能
3. 代码复杂度
