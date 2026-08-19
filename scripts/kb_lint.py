#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Knowledge Base Linter
用法: python3 kb_lint.py [vault路径]   (默认当前目录)

检查项：
  ① 规模统计
  ② frontmatter 合规性（OKF 必填字段 type）
  ③ frontmatter domain 与目录一致性
  ④ index.md 收录完整性
  ⑤ 概念网络（concept-graph.md）存在性检查
  ⑥ 各域 log.md 存在性
  ⑦ Markdown 链接死链检测（绝对路径 + wikilink）
  ⑧ 跨域 →→详见 指针解析率
  ⑨ 文件大小三级预警
  ⑩ sources/ 目录原文文件命名检查（*-原文.md）
退出码 0 = 全绿，非0 = 存在问题
"""
import os
import re
import sys
from collections import defaultdict

VAULT = sys.argv[1] if len(sys.argv) > 1 else "."
os.chdir(VAULT)

# 跳过的目录（隐藏目录 + sources 原文目录）
SKIP_DIRS = {".obsidian", ".git", ".trash", "templates", "docs", "scripts"}
# 结构文件（非知识文档）
STRUCTURE_FILES = {"index.md", "concept-graph.md", "log.md"}
# 根级结构文件
ROOT_DOCS = {"index.md", "log.md", "README.md", "LICENSE"}

# 文件大小限制（字节）
SIZE_LIMITS = {
    "root_index":   (15 * 1024, "根 index.md"),
    "domain_index": (30 * 1024, "领域 index.md"),
    "concept_graph":(45 * 1024, "concept-graph.md"),
    "knowledge":    (60 * 1024, "知识文档"),
}

problems = 0
warnings = 0


def is_domain_dir(d):
    """判断是否为领域目录：真实目录 + 不在跳过列表 + 不以.开头 + 含 md 文件"""
    if not os.path.isdir(d):
        return False
    if d.startswith("."):
        return False
    if d in SKIP_DIRS:
        return False
    # 检查目录下是否有 .md 文件（排除 sources 子目录）
    for fn in os.listdir(d):
        if fn.endswith(".md"):
            return True
    return False


def domains():
    return sorted(d for d in os.listdir(".") if is_domain_dir(d))


def knowledge_files():
    """返回所有知识文档（排除结构文件和 sources 目录）"""
    out = []
    for d in domains():
        for fn in os.listdir(d):
            fp = os.path.join(d, fn)
            if os.path.isdir(fp):
                continue  # 跳过子目录如 sources/
            if fn.endswith(".md") and fn not in STRUCTURE_FILES:
                out.append(fp)
    return sorted(out)


def parse_frontmatter(path):
    """解析 YAML frontmatter，返回 dict"""
    result = {}
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    except:
        return result
    if not lines or lines[0].strip() != "---":
        return result
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            break
        line = lines[i].strip()
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            result[key] = val
    return result


def strip_code(line):
    """去掉行内代码，避免误判示例语法"""
    return re.sub(r"`[^`]*`", "", line)


def heading_anchors(path):
    """解析 md 文件的所有标题文本"""
    names = set()
    if not os.path.exists(path):
        return names
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"^#{1,6}\s+(.+)", line.rstrip())
                if m:
                    h = m.group(1).strip()
                    names.add(h)
                    # 支持 Obsidian 标题别名 [alias]
                    names.add(re.sub(r"\s*\[[^\]]+\]", "", h).strip())
                    for a in re.findall(r"\[([^\]]+)\]", h):
                        names.add(a.strip())
    except:
        pass
    return names


def concept_anchors(path):
    """解析 concept-graph.md 的 #### 级概念标题"""
    names = set()
    if not os.path.exists(path):
        return names
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"^#### (.+)", line.rstrip())
                if not m:
                    continue
                raw = m.group(1).strip()
                base = re.sub(r"\s*\[[^\]]+\]", "", raw).strip()
                names.add(base)
                names.add(raw)
                for a in re.findall(r"\[([^\]]+)\]", raw):
                    names.add(a.strip())
    except:
        pass
    return names


# ============================================================
# 开始体检
# ============================================================

print("=" * 60)
print(f"  AI Knowledge Base Linter  —  {os.path.abspath('.')}")
print("=" * 60)

domain_list = domains()
docs = knowledge_files()

# ① 规模
print(f"\n① 规模：{len(domain_list)} 个领域 / {len(docs)} 篇知识文档")

# ② frontmatter 合规性（OKF 标准：type 必填）
missing_type = []
for f in docs:
    fm = parse_frontmatter(f)
    if "type" not in fm or not fm["type"]:
        missing_type.append(f)
tag = "✅" if not missing_type else "❌"
print(f"\n② OKF frontmatter（type 必填）：{len(docs)-len(missing_type)}/{len(docs)}  {tag}")
for f in missing_type:
    print(f"     缺失 type 字段: {f}")
problems += len(missing_type)

# ③ domain 一致性
bad_domain = []
for f in docs:
    fm = parse_frontmatter(f)
    if "domain" in fm and fm["domain"]:
        d = os.path.dirname(f)
        if fm["domain"] != d:
            bad_domain.append((f, fm["domain"]))
print(f"\n③ frontmatter domain 与目录一致：{'✅ 全部一致' if not bad_domain else f'❌ {len(bad_domain)} 处不一致'}")
for p, v in bad_domain:
    print(f"     {p}  domain={v}")
problems += len(bad_domain)

# ④ index.md 收录完整性
idx_miss = []
for d in domain_list:
    idx = os.path.join(d, "index.md")
    if not os.path.exists(idx):
        idx_miss.append(f"{d}: 缺 index.md")
        continue
    t = open(idx, encoding="utf-8").read()
    actual = [fn[:-3] for fn in os.listdir(d)
              if fn.endswith(".md") and fn not in STRUCTURE_FILES]
    for a in actual:
        if a not in t:
            idx_miss.append(f"{d}: index.md 未收录《{a}》")
print(f"\n④ index.md 收录完整性：{'✅ 全部收录' if not idx_miss else f'❌ {len(idx_miss)} 处'}")
for x in idx_miss:
    print(f"     {x}")
problems += len(idx_miss)

# ⑤ concept-graph.md 存在性
no_cg = []
for d in domain_list:
    cg = os.path.join(d, "concept-graph.md")
    if not os.path.exists(cg):
        no_cg.append(d)
print(f"\n⑤ concept-graph.md（WanGu 增强层）：{'✅ 齐全' if not no_cg else f'⚠️ 缺 {len(no_cg)} 个（可选）'}")
for d in no_cg:
    print(f"     缺: {d}/concept-graph.md")
warnings += len(no_cg)

# ⑥ log.md
nolog = [d for d in domain_list if not os.path.exists(os.path.join(d, "log.md"))]
print(f"\n⑥ 各域 log.md：{'✅ 齐全' if not nolog else f'❌ 缺 {len(nolog)} 个'}")
for d in nolog:
    print(f"     缺: {d}/log.md")
problems += len(nolog)

# ⑦ Markdown 链接死链检测（支持绝对路径 /path.md 和 wikilink [[path]]）
all_md = {}
heading_of = {}
basename_map = defaultdict(list)

for r, ds, fs in os.walk("."):
    ds[:] = [x for x in ds if not x.startswith(".") and x not in SKIP_DIRS]
    for fn in fs:
        if not fn.endswith(".md"):
            continue
        full = os.path.join(r, fn)
        rel = os.path.normpath(full)[:-3].lstrip("./")
        all_md[rel] = full
        basename_map[os.path.basename(rel)].append(rel)
        heading_of[rel] = heading_anchors(full)

dead_links = []
total_links = 0

# 绝对路径 markdown 链接: [text](/path/file.md)
ABS_LINK = re.compile(r'\[([^\]]+)\]\(/([^)]+\.md)\)')
# wikilink: [[path#anchor|display]]
WIKI_LINK = re.compile(r"\[\[([^\]]+)\]\]")

for r, ds, fs in os.walk("."):
    ds[:] = [x for x in ds if not x.startswith(".") and x not in SKIP_DIRS]
    for fn in fs:
        if not fn.endswith(".md"):
            continue
        p = os.path.join(r, fn)
        rel_self = os.path.normpath(p)[:-3].lstrip("./")
        in_fence = False
        try:
            lines = open(p, encoding="utf-8").readlines()
        except:
            continue
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            clean_line = strip_code(line)

            # 绝对路径 markdown 链接
            for m in ABS_LINK.finditer(clean_line):
                total_links += 1
                target_path = m.group(2).strip()
                # 去掉开头的 / 和 .md 后缀
                target_rel = target_path.lstrip("/")[:-3]
                if target_rel in all_md:
                    continue  # 文件存在，OK
                # 检查带不带锚点
                if "#" in target_rel:
                    path_part, _, anc = target_rel.partition("#")
                    if path_part in all_md:
                        if anc.strip() not in heading_of.get(path_part, set()):
                            dead_links.append(f"{p}:{i}  [{m.group(1)}](/{target_path})")
                    else:
                        dead_links.append(f"{p}:{i}  [{m.group(1)}](/{target_path})")
                else:
                    dead_links.append(f"{p}:{i}  [{m.group(1)}](/{target_path})")

            # wikilink
            for m in WIKI_LINK.finditer(clean_line):
                total_links += 1
                inner = m.group(1).strip()
                target = inner.split("|", 1)[0].strip()
                if target.startswith("#"):
                    if target[1:].strip() not in heading_of.get(rel_self, set()):
                        dead_links.append(f"{p}:{i}  [[{inner}]]")
                else:
                    path_part, _, anc = target.partition("#")
                    path_part = path_part.strip()
                    if path_part in all_md:
                        if anc and anc.strip() not in heading_of.get(path_part, set()):
                            dead_links.append(f"{p}:{i}  [[{inner}]]")
                    else:
                        cand = basename_map.get(path_part, [])
                        if len(cand) >= 1:
                            if anc and anc.strip() not in heading_of.get(cand[0], set()):
                                dead_links.append(f"{p}:{i}  [[{inner}]]")
                        else:
                            if anc:
                                if anc.strip() not in heading_of.get(rel_self, set()):
                                    dead_links.append(f"{p}:{i}  [[{inner}]]")
                            else:
                                if path_part not in heading_of.get(rel_self, set()):
                                    dead_links.append(f"{p}:{i}  [[{inner}]]")

print(f"\n⑦ Markdown 链接：有效 {total_links-len(dead_links)} 条，死链 {len(dead_links)} {'✅' if not dead_links else '❌'}")
for x in dead_links:
    print(f"     {x}")
problems += len(dead_links)

# ⑧ 跨域 →→详见 指针解析率
cg_anchors = {}
for d in domain_list:
    p = os.path.join(d, "concept-graph.md")
    if os.path.exists(p):
        cg_anchors[p] = concept_anchors(p)

ptr_total = 0
ptr_ok = 0
unmatched_ptrs = []

PTR_TICK = re.compile(r"→→详见\s*`\.\./([^/`]+)/([^`#]+)#([^`]+)`")
PTR_BARE = re.compile(r"→→详见\s*\[\[([^\]]+)\]\]")
PTR_MD = re.compile(r"→→详见\s*\[[^\]]+\]\(/([^)]+\.md)\)")

for src in cg_anchors:
    try:
        with open(src, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                # 反引号包裹的路径格式
                for m in PTR_TICK.finditer(line):
                    ptr_total += 1
                    tgt_dom, tgt_file, anchor = m.group(1), m.group(2), m.group(3).strip()
                    tgt = os.path.join(tgt_dom, tgt_file)
                    pool = cg_anchors.get(tgt, set()) | heading_anchors(tgt + ".md")
                    if anchor in pool:
                        ptr_ok += 1
                    else:
                        unmatched_ptrs.append(f"{src}:{i}  #{anchor} -> {tgt}")

                # wikilink 格式
                for m in PTR_BARE.finditer(line):
                    ptr_total += 1
                    inner = m.group(1).strip()
                    target = inner.split("|", 1)[0].strip()
                    path_part, _, anc = target.partition("#")
                    anc = anc.strip()
                    if path_part in all_md:
                        if anc and anc in heading_of.get(path_part, set()):
                            ptr_ok += 1
                        elif not anc:
                            ptr_ok += 1
                        else:
                            unmatched_ptrs.append(f"{src}:{i}  [[{inner}]]")
                    else:
                        cand = basename_map.get(path_part, [])
                        if cand and (not anc or anc in heading_of.get(cand[0], set())):
                            ptr_ok += 1
                        else:
                            unmatched_ptrs.append(f"{src}:{i}  [[{inner}]]")
    except:
        pass

rate = (ptr_ok / ptr_total * 100) if ptr_total else 100
print(f"\n⑧ 跨域 →→详见 指针：{ptr_ok}/{ptr_total} 精确命中（{rate:.1f}%）{'✅' if not unmatched_ptrs else '❌'}")
for x in unmatched_ptrs:
    print(f"     悬空: {x}")
problems += len(unmatched_ptrs)

# ⑨ 文件大小三级预警
print("\n⑨ 文件大小三级预警（🟢<80% 🟡80-100% 🔴>100%）")
size_warn = 0
size_rows = []

for d in domain_list:
    # index.md
    p = os.path.join(d, "index.md")
    if os.path.exists(p):
        s = os.path.getsize(p)
        limit, name = SIZE_LIMITS["domain_index"]
        size_rows.append((s / limit, p, s, limit, name))
    # concept-graph.md
    p = os.path.join(d, "concept-graph.md")
    if os.path.exists(p):
        s = os.path.getsize(p)
        limit, name = SIZE_LIMITS["concept_graph"]
        size_rows.append((s / limit, p, s, limit, name))

# 根 index.md
if os.path.exists("index.md"):
    s = os.path.getsize("index.md")
    limit, name = SIZE_LIMITS["root_index"]
    size_rows.append((s / limit, "index.md", s, limit, name))

# 知识文档
for f in docs:
    s = os.path.getsize(f)
    limit, name = SIZE_LIMITS["knowledge"]
    size_rows.append((s / limit, f, s, limit, name))

for r, p, s, limit, name in sorted(size_rows, reverse=True):
    if r >= 0.8:
        flag = "🔴" if r > 1 else "🟡"
        size_warn += 1
        print(f"     {flag} {p}: {s/1024:.1f}KB / {limit//1024}KB ({r*100:.0f}%)")

if not size_warn:
    print("     ✅ 全部 🟢")

# ⑩ sources/ 目录原文文件命名检查
print("\n⑩ sources/ 原文文件命名检查（*-原文.md）")
src_bad = []
for d in domain_list:
    src_dir = os.path.join(d, "sources")
    if not os.path.isdir(src_dir):
        continue
    for fn in os.listdir(src_dir):
        if fn.endswith(".md") and not fn.endswith("-原文.md") and fn != ".gitkeep":
            src_bad.append(os.path.join(src_dir, fn))

if src_bad:
    print(f"     ⚠️  {len(src_bad)} 个文件不符合命名约定（建议加 -原文 后缀）")
    for x in src_bad:
        print(f"     {x}")
else:
    print("     ✅ 命名规范")

warnings += len(src_bad)

# ============================================================
# 结论
# ============================================================

print("\n" + "=" * 60)
if problems == 0 and warnings == 0:
    print(f"  体检结论：✅ 全绿，无待修复项")
elif problems == 0:
    print(f"  体检结论：✅ 通过（{warnings} 个警告，可选优化）")
else:
    print(f"  体检结论：❌ 共 {problems} 个待修复项，{warnings} 个警告")
print("=" * 60)

sys.exit(0 if problems == 0 else 1)
