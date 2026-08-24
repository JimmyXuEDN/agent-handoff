## Context Summary

Stooland Phase 1 完成报告 Stooland 是一个 stool booking 平台，用户可以预订酒吧的高脚凳。Phase 1 目标是实现基础预订流程。 1. 用户系统

## Current State

created_at TIMESTAMP DEFAULT NOW() status VARCHAR(20) DEFAULT 'pending', created_at TIMESTAMP DEFAULT NOW()

## Technical Details

- 后端：Node.js
- 选择日期/时间
- UI/UX
```sql
CREATE TABLE venues (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    phone VARCHAR(20),
    owner_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE menus (
    id SERIAL PRIMARY KEY,
    venue_id INTEGER REFERENCES venues(id),
    name VARCHAR(255),
    description TEXT,
    price DECIMAL(10,2),
    category VARCHAR(100)
);

CREATE TABLE reservations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    venue_id INTEGER REFERENCES venues(id),
    stool_count INTEGER,
    date DATE,
    time TIME,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);
```

```
用户浏览 → 选择商家 → 选择菜单项 → 选择日期/时间 → 选择数量 → 确认 → 支付 → 完成
```
