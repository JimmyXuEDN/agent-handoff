# Production Intelligence Layer
# 视频生产智能编排层

> **Canonical Architecture Source of Truth**
> 本文档是 Stooland 核心架构的真源定义，用于指导产品演进、Agent 理解系统、判断 feature 归属、防止架构认知退化。

---

## 1. Executive Definition

### Production Intelligence Layer

**English:**
Stooland is not an AI video generator. Stooland is a Production Intelligence System that orchestrates templates, materials, identities, and generation pipelines to transform creative intent into reliable, high-quality video artifacts at scale.

**中文：**
Stooland 不是简单的 AI 视频生成工具。Stooland 是一个视频生产智能编排系统，通过统一协调模板、素材、个人IP资产以及 AI 生成管线，将创意目标稳定转化为规模化、高质量的视频产品。

### Why Stooland is NOT:

| Misconception | Why It's Wrong |
|---|---|
| AI video generator | Generation is one step in a multi-stage production intelligence pipeline. Stooland orchestrates what to generate, how to generate it, and when to fall back — not just "generate a video." |
| Automatic editor | Editing is rule-based mechanical assembly. Stooland makes production decisions: which material to use, which pipeline to route through, how to balance quality vs. cost vs. consistency. |
| Template engine | A template engine applies static configs. Stooland's template system is an orthogonal dimension model (Slot × Scene) that dynamically selects and assembles production strategies. |

### Core Transformation Model

```
Creative Intent
      ↓
Production Intelligence Layer
      ↓
Video Artifact
```

**中文：**

```
创作目标
      ↓
视频生产智能编排层
      ↓
视频成品
```

The Production Intelligence Layer is the system between intent and artifact. It does not merely execute — it decides, routes, optimizes, and adapts.

---

## 2. Architecture Model

### Layered Architecture

```
┌─────────────────────────────────────────────┐
│           Account Layer 账号层               │
│         "Who am我是谁?"                      │
├─────────────────────────────────────────────┤
│           Direction Layer 方向层             │
│      "How should I communicate?"            │
├─────────────────────────────────────────────┤
│           Template Layer 模板层              │
│    "How should production be structured?"   │
├─────────────────────────────────────────────┤
│      Material Intelligence Layer            │
│              素材智能层                      │
│     "What visual resources to use?"         │
├─────────────────────────────────────────────┤
│     Generation Pipeline Layer               │
│           生成管线层                         │
│   "How to generate each visual element?"    │
├─────────────────────────────────────────────┤
│         Runtime Assembly 运行时装配          │
│     "How to produce the final artifact?"    │
├─────────────────────────────────────────────┤
│       Final Video Artifact 视频成品          │
└─────────────────────────────────────────────┘
```

### Layer Responsibilities

| Layer | English | Chinese | Responsibility |
|---|---|---|---|
| **Account** | Account Layer | 账号层 | Identity, brand preference, authenticity requirements, material preference, generation pipeline preference |
| **Direction** | Direction Layer | 方向层 | Communication style, template selection, visual language, material policy, voice style |
| **Template** | Template Layer | 模板层 | Slot definitions, scene structure, assembly channels, rendering definition |
| **Material Intelligence** | Material Intelligence Layer | 素材智能层 | Material routing, self-built library, stock integration, quality/cost optimization |
| **Generation Pipeline** | Generation Pipeline Layer | 生成管线层 | Reference image strategy, video generation strategy, model selection, pipeline composition |
| **Runtime Assembly** | Runtime Assembly | 运行时装配 | Final artifact construction, temporal assembly, output rendering |

---

## 3. Orthogonal Template Architecture

### Orthogonal Template Model
### 正交二维模板模型

#### The Problem with Traditional Templates

Traditional template systems use a flat structure:

```
Default Template
  ├── voice
  ├── subtitle
  └── video
```

This model cannot support:

- B端产品介绍 (B2B product introductions)
- 知识分享 (Knowledge sharing)
- 短剧 (Short drama)
- 品牌视频 (Brand videos)
- 教程类视频 (Tutorial videos)

Each content type requires fundamentally different production strategies, temporal structures, and visual approaches. A flat template creates an explosion of one-off configurations.

#### The Slot × Scene Model

Stooland introduces an orthogonal two-dimensional template model:

```
Slot Model (内容槽模型)
    ×
Scene Model (场景结构模型)
```

**Slot** (内容槽):

Responsible for:

- Content components (内容组件)
- Material requirements (素材需求)
- Assembly strategy (装配策略)

Each slot defines *what* content goes where and *what resources* it needs.

**Scene** (场景):

Responsible for:

- Temporal structure (时间结构)
- Presentation mode (呈现方式)
- Pacing / rhythm (节奏)

Each scene defines *how* content is presented over time.

#### Why Slot × Scene Avoids Template Explosion

With N slot types and M scene types, the system supports N × M combinations using only N + M definitions. A flat template system would require N × M individual template files.

```
Flat approach:     10 slots × 5 scenes = 50 templates
Orthogonal approach: 10 + 5 = 15 definitions → 50 combinations
```

This is not a theoretical optimization — it is the only viable architecture for a system that must serve diverse content types without maintaining an unmanageable template catalog.

---

## 4. Material Intelligence System

### Material Intelligence System
### 素材智能编排系统

#### Core Principle: Materials Are Not Files

> **Architecture Decision:** Materials are Production Decision Resources, not static files.

A material is a resource that carries routing metadata, quality signals, cost attributes, and consistency constraints. The system does not "pick a file" — it makes a production decision.

#### Self-Built Material Library
#### 自建高质量素材库

Value proposition:

- **Cost reduction** — 降低对外部素材的依赖成本
- **Authenticity** — 提升内容真实感和品牌一致性
- **Visual quality** — 自建素材库保证视觉质量下限

Self-built materials are the highest-priority resource for accounts that require brand consistency and authenticity.

#### External Stock Integration
#### 第三方高质量素材生态

Includes:

- Pexels
- Pixabay

> **Architecture Decision:** Stock footage is not a fallback mechanism. It is a High Quality Visual Source integrated into the material routing policy. Stock materials carry their own quality/cost/authenticity signals and compete on equal footing with self-built materials in the routing decision.

#### Material Routing Policy
#### 素材路由策略

Different slots have different material routing strategies. The routing policy is the core of material intelligence.

##### Host / Personal IP Slot

```
ip_clip (个人IP素材)
    ↓ (priority)
reference guided generation (参考图引导生成)
    ↓ (fallback)
AI generation (AI生成)
```

##### Demo Content Slot

```
self_built material (自建素材)
    ↓ (priority)
html_clip (HTML信息层)
    ↓
generic clip (通用素材)
    ↓
stock footage (第三方素材)
    ↓
AI generation (AI生成)
```

##### Material Routing Summary

Material priority is fundamentally an optimization strategy across three dimensions:

| Dimension | Chinese | Description |
|---|---|---|
| Quality | 质量 | Visual fidelity and production value |
| Cost | 成本 | Generation cost, licensing cost, assembly cost |
| Consistency | 一致性 | Brand consistency, identity consistency, style consistency |

The routing policy dynamically balances these three dimensions per slot, per account, per direction.

---

## 5. Personal Identity Asset System

### Personal Identity Asset Layer
### 个人IP身份资产层

#### Core Principle: Personal IP Is Not Ordinary Material

> **Architecture Decision:** Personal Identity Assets are a distinct system category, not a subset of the material library.

Personal IP assets carry identity constraints that ordinary materials do not:

- Facial consistency across clips
- Behavioral consistency (reaction patterns, gestures)
- Voice consistency
- Brand association requirements

#### Asset Categories

| Category | English | Chinese | Description |
|---|---|---|---|
| IP asset library | IP资产库 | IP资产库 | Core identity reference materials |
| Reaction clips | 反应片段 | 反应片段 | Facial/body reaction clips for emotional continuity |
| Action clips | 动作片段 | 动作片段 | Branded action sequences |
| Identity consistency | 身份一致性 | 身份一致性 | Cross-clip identity preservation rules |
| AI fallback | AI后备方案 | AI后备方案 | AI-generated identity-consistent content when real clips unavailable |

#### Real IP Clip vs. AI Avatar

The system distinguishes between:

- **Real IP Clip** — Actual footage of the personal identity. Highest authenticity, highest value.
- **AI Avatar** — AI-generated representation. Used when real footage is unavailable or insufficient.

The routing between these is a production decision, not a simple toggle.

---

## 6. HTML Clip Information Density Engine

### HTML Clip Information Density Engine
### HTML/CSS 信息密度引擎

#### Core Principle: HTML Clip Is Not Subtitle

> **Architecture Decision:** HTML Clip is an Information Layer (信息增强层), not a text overlay.

Subtitles convey spoken content. HTML Clips convey structured information that enhances the viewer's understanding beyond what the visual alone provides.

#### Application Scenarios

| Application | English | Chinese | Description |
|---|---|---|---|
| Hook animation | Hook动画 | Hook动画 | Opening attention-capture animations |
| Chapter navigation | 章节导航 | 章节导航 | Content structure indicators |
| Key point card | 关键信息卡片 | 关键信息卡片 | Highlighted data or conclusions |
| Data visualization | 数据可视化 | 数据可视化 | Charts, numbers, comparisons |
| Comparison | 对比展示 | 对比展示 | Before/after, side-by-side |
| Product explanation | 产品说明 | 产品说明 | Feature callouts, specifications |

#### Core Quality Formula

```
Video Quality = Visual Quality × Information Density
```

**中文：**

```
视频质量 = 视觉质量 × 信息密度
```

A video with stunning visuals but low information density is entertainment. A video with high information density but poor visuals is a lecture. Stooland optimizes both dimensions simultaneously through the HTML Clip Engine.

---

## 7. Account / Direction / Template Ownership Model

### Configuration Boundary Definition
### 配置边界定义

Each layer owns a distinct set of decisions. Overlapping ownership creates ambiguity; missing ownership creates gaps.

#### Account Layer
#### 账号层

**Question answered:** "Who am I?" / "我是谁？"

Owns:

- Brand preference (品牌偏好)
- Authenticity requirements (真实性要求)
- Material preference (素材偏好)
- Generation pipeline preference (生成管线偏好)

The Account Layer is the highest-level configuration. It defines identity constraints that propagate downward through all layers.

#### Direction Layer
#### 方向层

**Question answered:** "How should I communicate?" / "我应该如何表达？"

Owns:

- Template selection (模板选择)
- Visual language (视觉语言)
- Material policy (素材策略)
- Voice style (语音风格)

The Direction Layer translates account identity into communication strategy.

#### Template Layer
#### 模板层

**Question answered:** "How should production be structured?" / "生产如何组织？"

Owns:

- Slot definitions (内容槽定义)
- Scene structure (场景结构)
- Assembly channels (装配通道)
- Rendering definition (渲染定义)

The Template Layer defines the structural skeleton that material and generation decisions fill.

#### Runtime Layer
#### 运行层

**Question answered:** "How to assemble actual artifact?" / "如何完成实际生产？"

Owns:

- Temporal assembly (时序装配)
- Final rendering (最终渲染)
- Output formatting (输出格式化)

The Runtime Layer executes the production plan defined by all upper layers.

---

## 8. AI Generation Pipeline Intelligence

### AI Generation Pipeline Intelligence
### AI生成管线智能策略

> **Architecture Decision:** Future competition is not about which model to choose. It is about designing the optimal production pipeline.

#### Core Principle

Different accounts and directions require different generation pipelines. The pipeline is not a static configuration — it is a dynamic strategy that adapts to content requirements.

#### Reference Image Strategy
#### 参考图策略

Covers:

- Whether reference images are needed (是否需要参考图)
- Seedream integration
- Flux integration
- Other image model integrations

Reference image strategy determines the visual grounding for generation. Accounts requiring high authenticity use reference-guided generation; accounts with creative freedom may skip references.

#### Video Generation Strategy
#### 视频生成策略

Covers:

- T2V (Text-to-Video)
- I2V (Image-to-Video)
- Reference guided generation (参考图引导生成)
- IP conditioned generation (IP条件生成)

#### Pipeline Per Account Example

**Account A — High Authenticity:**

```
High authenticity requirement
    ↓
Self-built material priority
    ↓
Reference image required
    ↓
I2V generation
```

**Account B — Creative Fantasy:**

```
Creative fantasy direction
    ↓
T2V generation
    ↓
No reference needed
```

The pipeline is an account-level decision, not a global configuration.

---

## 9. Account29 Reference Implementation

### Account29 Reference Implementation
### Account29 参考实现

> **Architecture Decision:** Account29 is not a special case. It is the Production Intelligence Layer Reference Implementation — the first complete instantiation of the full architecture.

#### Production Breakdown

| Component | Strategy | Chinese |
|---|---|---|
| Hook | HTML/CSS animation | HTML/CSS动画 |
| IP | Personal IP clips | 个人IP素材 |
| Information | HTML overlays | HTML信息层 |
| Main Visual | 4K self-built materials | 4K自建素材 |
| Fallback | Stock + AI generation | 第三方素材 + AI生成 |
| Pipeline | Account-specific generation strategy | 账号专属生成管线 |

#### Architecture Validation

Account29 validates each layer of the Production Intelligence Layer:

1. **Account Layer** — Brand identity, authenticity requirements, material preferences defined
2. **Direction Layer** — Communication style, visual language, template selection configured
3. **Template Layer** — Slot × Scene orthogonal model applied
4. **Material Intelligence** — Self-built library, stock integration, routing policy active
5. **Personal Identity IP** — Real IP clips, reaction clips, identity consistency enforced
6. **HTML Clip Engine** — Information density overlays applied
7. **Generation Pipeline** — Account-specific pipeline strategy configured

Account29 is the proof that the architecture works as an integrated system, not a collection of independent features.

---

## 10. Current Implementation Status

### Implementation Status
### 实现状态

| Capability | English | Status | Notes |
|---|---|---|---|
| Orthogonal Template | 正交模板 | **Implemented** | Slot × Scene model operational |
| Material Routing | 素材路由 | **Implemented** | Routing policy active per slot |
| IP Asset System | IP资产系统 | **Implemented** | Real clips + identity consistency |
| HTML Clip Engine | HTML信息引擎 | **Implemented** | Information density overlays |
| Stock Integration | 第三方素材集成 | **Implemented** | Pexels, Pixabay integrated |
| Generation Pipeline Policy | 生成管线策略 | **Partial** | Basic pipeline config exists; dynamic routing not yet implemented |
| Runtime Optimization Loop | 运行时优化闭环 | **Future** | Feedback loop from output quality back to pipeline decisions |

> **Note:** Gaps are documented honestly. The absence of a capability does not invalidate the architecture — it defines the evolution roadmap.

---

## 11. Product Moat Analysis

### Product Moat Analysis
### 产品护城河分析

#### Template Intelligence
#### 模板智能

**Why it's a moat:**

The orthogonal Slot × Scene model is not a UI convenience — it is a structural capability that enables serving diverse content types (B2B, knowledge sharing, short drama, brand, tutorial) from a unified system. Competitors using flat template models face an exponential maintenance burden as content types multiply.

**Barrier:** The model requires deep understanding of production workflows across content types. Each new content type adds dimensionality, not template count.

#### Material Intelligence
#### 素材智能

**Why it's a moat:**

Material routing is a production decision system, not a file picker. The routing policy encodes quality/cost/consistency optimization logic that improves with each account and each production run. Self-built material libraries compound in value over time.

**Barrier:** The routing policy is learned from production decisions, not hardcoded. The self-built library is a growing asset that new entrants cannot replicate quickly.

#### Identity Intelligence
#### 身份资产智能

**Why it's a moat:**

Personal IP assets carry identity constraints (facial consistency, behavioral patterns, voice profiles) that are account-specific and accumulate over time. Each personal IP developed on the platform becomes a lock-in asset — migrating means losing identity consistency.

**Barrier:** Identity assets are built through production history. They cannot be instantiated from scratch.

#### Generation Pipeline Intelligence
#### 生成管线智能

**Why it's a moat:**

The pipeline is not a model selection dropdown. It is a multi-stage strategy (reference image → generation model → post-processing → assembly) that is tuned per account and per direction. The optimal pipeline for a high-authenticity account is fundamentally different from a creative-fantasy account.

**Barrier:** Pipeline optimization requires production feedback data. Each account's pipeline is a proprietary configuration tuned to its specific quality/cost/consistency requirements.

#### Runtime Feedback Loop
#### 运行反馈闭环

**Why it's a moat (Future):**

When output quality feedback feeds back into pipeline decisions, the system gets better with each production run. This creates a data flywheel that widens the gap between Stooland and competitors with each video produced.

**Barrier:** Requires production volume. Early movers accumulate feedback data that later entrants cannot match.

#### Production Intelligence Flywheel
#### 生产智能飞轮

```
Template Intelligence → Better content structure
        ↓
Material Intelligence → Better visual resources
        ↓
Identity Intelligence → Stronger brand lock-in
        ↓
Pipeline Intelligence → Optimized generation
        ↓
Runtime Feedback → Improved decisions
        ↓
(cycles back to Template Intelligence with production data)
```

The five moat dimensions reinforce each other. Improving one improves the others. This flywheel is the core competitive advantage of Stooland.

---

## Appendix: Evidence Rules

When referencing code:
```
file:path:line
```

When making architecture decisions:
```
Architecture Decision
```

When describing future directions:
```
Future Evolution
```

**Prohibited:**

- Describing design goals as implemented capabilities
- Describing unconnected capabilities as runtime capabilities
- Generalizing Account29-specific logic as universal behavior

---

## Appendix: Acceptance Criteria

After reading this document, a new agent must understand:

**English:** "Stooland is a Production Intelligence System, not merely an AI video generator."

**中文：** "Stooland 的核心不是生成视频，而是把视频生产过程本身进行智能化编排。"

And must be able to answer:

1. Does a new feature belong to the core moat?
2. Which architecture layer should it belong to?
3. Should it enter the Canonical Architecture?
