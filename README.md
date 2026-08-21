# AI Knowledge Base

> Build your second brain, AI-ready.
>
> 构建你的 AI 时代第二大脑

---

## What is this? / 这是什么？

**English**

AI Knowledge Base is an opinionated starter kit for building a personal or team knowledge base optimized for both humans and AI agents. It follows the [Google Open Knowledge Format (OKF)](https://mer.vin/2026/07/okf-explained-google-cloud-open-knowledge-format-for-agent-ready-data-catalogs/) standard, with practical extensions for general-purpose knowledge management.

Unlike data-focused knowledge catalogs, this system is designed for **human knowledge** — books, frameworks, mental models, methodologies. Knowledge that you want to internalize, connect, and retrieve with AI assistance.

**中文**

AI Knowledge Base 是一套面向个人/团队的知识库启动套件，同时为人类阅读和 AI Agent 检索优化。它遵循 [Google Open Knowledge Format (OKF)](https://mer.vin/2026/07/okf-explained-google-cloud-open-knowledge-format-for-agent-ready-data-catalogs/) 标准，并针对通用知识管理场景做了实用扩展。

不同于面向数据的知识目录，这套系统是为**人类知识**设计的——书籍、方法论、思维模型、行事框架。那些你想要内化、关联、并通过 AI 快速调取的知识。

---

## Key Features / 核心特性

| Feature / 特性 | Description / 说明 |
|---------------|-------------------|
| **OKF Compatible** / OKF 兼容 | Fully compatible with Google OKF v0.2. Works with any OKF tooling. 完全兼容 Google OKF v0.2，可接入所有 OKF 工具链 |
| **Dual-layer Routing** / 双层路由 | Top-level domain navigation + per-domain document index. Progressive disclosure, LLM-friendly. 顶层领域导航 + 领域内文档索引，渐进式披露，对 LLM Context 友好 |
| **Concept Graph** / 概念关联图 | Each domain has a `concept-graph.md` that maps relationships between core concepts. Discover connections you didn't know existed. 每个领域独立的概念关联网络，发现你不知道的知识关联 |
| **Dual-dimension Index** / 双维度索引 | Content triggers + scenario triggers. Users describe problems, not knowledge names — scenario triggers are the key to hit rate. 内容维度 + 场景维度双触发。用户说的是问题，不是知识名——场景触发才是命中率关键 |
| **Authority System** / 信度体系 | Four-tier knowledge reliability: Empirical > Framework > Practice > Opinion. For arbitrating when sources conflict. 四档知识可信度：实证 > 框架 > 实践 > 观点，用于多源冲突时仲裁 |
| **Lint Tool** / 体检工具 | Built-in quality checker for frontmatter consistency, dead links, file size, index coverage, and more. 内置质量检查工具：frontmatter 一致性、死链、文件大小、索引全覆盖等 |

---

## Architecture / 架构

```
ai-knowledge-base/
├── index.md                    # Top-level domain navigation / 顶层领域导航
├── log.md                      # Root changelog / 根变更日志
├── docs/                       # Specification documents / 规范文档
│   ├── 知识库录入规范.md        # Knowledge intake spec
│   ├── 知识库检索规范.md        # Retrieval workflow spec
│   └── okf-compatibility.md    # OKF compatibility guide
├── templates/                  # Template files / 模板
│   ├── concept-template.md
│   ├── index-template.md
│   └── concept-graph-template.md
├── example-pyramid-principle/  # Example domain / 示例领域
│   ├── index.md                # Domain document index
│   ├── concept-graph.md        # Concept relationship map
│   ├── log.md                  # Domain changelog
│   ├── 金字塔原理.md            # Sample knowledge document
│   └── sources/                # Source materials (optional)
└── scripts/
    └── kb_lint.py              # Quality lint tool / 体检脚本
```

### Standard vs Enhanced / 标准层 vs 增强层

- **OKF Standard Layer / OKF 标准层**: `index.md`, `log.md`, concept files with YAML frontmatter — everything required by the OKF spec.
- **WanGu Enhanced Layer / WanGu 增强层**: `concept-graph.md`, dual-dimension index, `authority` field — extensions that improve the knowledge management experience. Fully optional.

See [OKF Compatibility](docs/okf-compatibility.md) for details.

---

## Quick Start / 快速开始

### 1. Use this template / 使用模板

Click "Use this template" on GitHub, or clone the repository:

```bash
git clone https://github.com/clarksprite/ai-knowledge-base.git my-knowledge-base
cd my-knowledge-base
```

### 2. Set up your first domain / 创建第一个领域

1. Copy the example domain as a starting point:
   ```bash
   cp -r example-pyramid-principle my-domain
   ```
2. Edit `my-domain/index.md` to add your documents
3. Edit `my-domain/concept-graph.md` to map concept relationships
4. Add your knowledge documents using `templates/concept-template.md`
5. Update the root `index.md` to list your new domain

### 3. Add knowledge / 录入知识

Follow the [Knowledge Intake Specification](docs/知识库录入规范.md) (Chinese).

Short version:
1. Read source material, determine which domain it belongs to
2. Write the distilled knowledge document (must be self-contained)
3. Update `index.md` with content + scenario triggers
4. Update `concept-graph.md` with relevant concept connections
5. Update `log.md`
6. Run `kb_lint.py` to validate

### 4. Retrieve with AI / AI 检索

Follow the [Knowledge Retrieval Specification](docs/知识库检索规范.md) (Chinese).

The five-step retrieval workflow:
1. Read root `index.md` → match domain
2. Read domain `index.md` → locate document + anchor
3. Read relevant sections of the document
4. Read `concept-graph.md` → discover related concepts
5. **Adoption judgment** — deduplicate, prioritize, decide what actually goes into the answer

---

## Project Structure / 项目结构

### File Types / 文档类型

| type | Description / 说明 | Location / 位置 |
|------|-------------------|----------------|
| `Navigation` | Top-level domain router / 顶层领域导航 | Root `index.md` |
| `Index` | Domain document index / 领域索引 | Each domain `index.md` |
| `ConceptGraph` | Concept relationship map / 概念关联网络 | Each domain `concept-graph.md` |
| `BookSummary` | Book essence / 书籍精华 | Domain root |
| `Framework` | Methodology framework / 方法论框架 | Domain root |
| `Model` | Mental model / 思维模型 | Domain root |
| `Spec` | Specification document / 规范文档 | `docs/` |
| `Log` | Change history / 变更日志 | Root and each domain |

### Frontmatter Fields / 元数据字段

All markdown files start with a YAML frontmatter block.

**Required fields:**
- `type` — Concept type (see table above)
- `title` — Display name
- `description` — One-line summary (30-80 chars)

**WanGu extended fields:**
- `domain` — Domain name (must match directory name)
- `tags` — Array of 3-8 tags
- `authority` — Knowledge reliability tier (`实证` / `框架` / `实践` / `观点`)
- `created` — Creation date (YYYY-MM-DD)
- `updated` — Last updated date (YYYY-MM-DD)

---

## Tools / 工具

### kb_lint.py — Knowledge Base Linter

```bash
python3 scripts/kb_lint.py /path/to/your/vault
```

Checks:
- Frontmatter consistency (domain matches directory, required fields present)
- Dead link detection (wikilinks and markdown links)
- Index coverage (all documents listed in index)
- File size warnings
- Concept graph orphan detection
- Log completeness

---

## FAQ / 常见问题

### Q: Why not just use Notion / Obsidian / any note app?

This is not a note-taking app — it's a **knowledge architecture**. You can use it with Obsidian (recommended), VS Code, or any markdown editor. The value is in the structure, conventions, and AI-optimized design — not the tool.

### Q: Why OKF? Why not just markdown files?

OKF gives us a standard baseline. If everyone invents their own markdown structure, there's no interoperability. By following OKF, your knowledge base works with any OKF-compatible AI agent or tool. Our extensions are additive, not breaking.

### Q: Do I need to keep source files?

No, it's optional. Source files (in `sources/` directory, suffixed with `-原文`) are useful for beginners to trace back their distillation. Advanced users can skip them — the constraint forces you to write better distilled knowledge.

### Q: Can I use this for a team, not just personal use?

Absolutely. The architecture scales to teams. For team use, we recommend:
- Adding `owner` field to frontmatter
- Adding review workflow in `log.md`
- Using `verified` field (OKF standard) for review tracking

---

## License / 许可证

MIT License. See [LICENSE](LICENSE) for details.

---

## Acknowledgments / 致谢

- Inspired by Andrej Karpathy's [LLM Wiki](https://github.com/karpathy/llm-wiki) paradigm
- Built on [Google Cloud Open Knowledge Format (OKF)](https://mer.vin/2026/07/okf-explained-google-cloud-open-knowledge-format-for-agent-ready-data-catalogs/)
- Maintained by WanGu
