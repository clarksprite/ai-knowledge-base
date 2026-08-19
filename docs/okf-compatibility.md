---
type: Spec
title: OKF Compatibility
description: How this knowledge base aligns with and extends the Google Open Knowledge Format (OKF) v0.2.
---

# OKF 兼容性说明

## 概述

本知识库以 Google **Open Knowledge Format (OKF) v0.2** 为基础标准，同时在此之上增加了若干面向个人/团队通用知识管理的增强扩展。

> OKF 是 Google Cloud 提出的开放知识格式，核心思想是：用 markdown 文件 + YAML frontmatter 包装知识，用目录表达层级，用 index.md 做渐进式披露，让知识像代码一样可版本控制、可 git diff、可被 AI Agent 直接消费。

## 标准层：完全兼容 OKF v0.2

以下设计与 OKF 规范完全一致：

| OKF 约定 | 本项目实现 | 说明 |
|---------|-----------|------|
| Knowledge Bundle | 整个仓库即为一个 bundle | 自包含的知识目录树 |
| Concept | 每个 `.md` 知识文档 | 一个文件 = 一个概念 |
| Concept ID | 文件相对路径（不含 `.md`） | 如 `思维方法/金字塔原理` |
| `index.md` | 每层目录的 `index.md` | 渐进式披露入口 |
| `log.md` | 每层目录的 `log.md` | 时间倒序变更日志 |
| YAML frontmatter | 所有文件顶部的 YAML 块 | `type` 为唯一必填字段 |
| Markdown 链接 | 文档间的绝对路径链接 | `[文本](/领域/文件名.md)` |
| `sources/` 目录 | 各领域的 `sources/` 子目录 | 存放原文/参考资料 |

## 增强层：WanGu 扩展

以下是本项目在 OKF 基础上的扩展设计，属于"增强层"——不使用也完全符合 OKF 标准，使用了能获得更好的知识管理体验。

### 1. concept-graph.md（概念关联图）

- **OKF 标准**：链接散落在各文档正文中，没有全局视图
- **WanGu 扩展**：每个领域有独立的 `concept-graph.md`，集中管理核心概念之间的关联关系
- **价值**：解决"我知道 A，但我不知道还有个 B 跟 A 有关"的知识盲区问题
- **对 AI 的价值**：作为二级索引，发现通过关键词匹配不到的关联

### 2. 双维度触发索引

- **OKF 标准**：`index.md` 只列文件列表 + 简短描述
- **WanGu 扩展**：`index.md` 增加**内容维度**和**场景维度**双触发关键词
- **价值**：场景维度触发是命中率的关键——用户描述的是问题场景，不是知识名称

### 3. authority 信度体系

- **OKF 标准**：`verified[]` 字段记录"谁审核过"（Human / Machine / Agent）
- **WanGu 扩展**：`authority` 字段标记"知识本身的证据等级"（实证 / 框架 / 实践 / 观点）
- **差异**：OKF 的 trust tier 关注的是**生产过程的可信度**，authority 关注的是**知识本身的性质**
- **兼容方式**：两个体系可以并存，互不冲突

### 4. 双层路由结构

- **OKF 标准**：可以任意层级嵌套
- **WanGu 扩展**：固定双层（领域 → 文档），顶层 `index.md` 做领域路由
- **价值**：结构简单可预测，对 LLM Context Window 友好，渐进式披露效果最佳

## 前端 matter 字段对照

| 字段 | OKF 标准 | WanGu 扩展 | 说明 |
|------|---------|-----------|------|
| `type` | ✅ 必填 | ✅ 必填 | 概念类型 |
| `title` | ✅ 推荐 | ✅ 必填 | 显示名称 |
| `description` | ✅ 推荐 | ✅ 必填 | 一句话描述 |
| `tags` | ✅ 可选 | ✅ 推荐 | 标签 |
| `sources[]` | ✅ 可选 | ➖ 不使用 | OKF 的 sources 记录数据来源；我们用 `sources/` 目录存原文文件 |
| `generated` | ✅ 可选 | ➖ 不使用 | 生产者信息 |
| `verified[]` | ✅ 可选 | ➖ 可选 | 审核记录 |
| `status` | ✅ 可选 | ➖ 可选 | draft/stable/deprecated |
| `stale_after` | ✅ 可选 | ➖ 可选 | 过期时间 |
| `domain` | ❌ 无 | ✅ 扩展 | 所属领域 |
| `authority` | ❌ 无 | ✅ 扩展 | 知识信度等级 |
| `created` | ❌ 无 | ✅ 扩展 | 创建日期 |
| `updated` | ❌ 无 | ✅ 扩展 | 更新日期 |

## 验证 OKF 兼容性

如果需要验证一个 bundle 是否符合 OKF 标准：

1. 所有 `.md` 文件都有 YAML frontmatter，且至少包含 `type` 字段
2. 每层目录可以有 `index.md`（可选但推荐）
3. 文档间使用 markdown 绝对路径链接
4. 概念 ID = 相对路径（不含 `.md`）

只要满足以上四条，就符合 OKF 规范。WanGu 扩展的字段和文件都属于"额外信息"，不影响兼容性。
