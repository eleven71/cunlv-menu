# -*- coding: utf-8 -*-
"""村驴菜谱 JSONL → recipes.js 转换脚本（含食材归一化）

用法:
    python update_data.py [recipe_db.jsonl路径]   # 从上游 JSONL 重新生成（会再合并本地补充库）
    python enrich_data.py                          # 只给现有 recipes.js 补归一化字段

说明:
    1) 归一化(ings_norm)把食材变体合并为标准名（手枪鸡腿→鸡腿、五花肉馅→肉馅），
       供网页"冰箱选材"功能做精确匹配。归一化规则见 norms.py（两脚本共用）。
    2) 数据来源有两层：上游 Cunlv-Skill 的 recipe_db.jsonl（主库）+
       本仓库 data/recipe_db_extra.jsonl（补充库，字段/格式与上游完全一致）。
       合并时按 video_bvid 去重，主库优先——上游以后补齐了同一条，本地补充条目自动失效。
"""
import json, os, collections, sys
from datetime import date
import norms

# 用法: python update_data.py [recipe_db.jsonl路径]
# 默认从上游项目 clone 目录读取（../Cunlv-Skill/references/recipe_db.jsonl）
BASE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, '..', 'Cunlv-Skill', 'references', 'recipe_db.jsonl')
EXTRA = os.path.join(BASE, 'data', 'recipe_db_extra.jsonl')
DST = os.path.join(BASE, 'data', 'recipes.js')


def load_rows(path):
    """逐行读取 JSONL，坏行跳过并打印原因。"""
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception as e:
                print("SKIP:", path, e)
    return rows


# 主库是外部依赖（上游仓库里的文件），缺了绝不能继续——
# 否则 recipes.js 会被重写成只剩补充库的几十道，把现有菜谱全部覆盖掉。
_main_rows = load_rows(SRC)
if not _main_rows:
    sys.exit(
        f"[中止] 主库为空或不存在: {SRC}\n"
        f"主库 recipe_db.jsonl 不在本仓库，需要通过以下任一方式提供:\n"
        f"  1) 把上游项目 clone 到与本仓库相邻的目录，使其位于 ../Cunlv-Skill/references/recipe_db.jsonl\n"
        f"  2) 显式传入路径: python update_data.py /path/to/recipe_db.jsonl\n"
        f"为避免覆盖现有 data/recipes.js，本次不生成任何文件。"
    )

recipes = []
seen_bvid = set()
stat = collections.Counter()

for path, label in ((SRC, "主库"), (EXTRA, "补充库")):
    rows = load_rows(path)
    new = 0
    for r in rows:
        bvid = r.get("video_bvid", "")
        if bvid and bvid in seen_bvid:
            stat["重复跳过"] += 1
            continue
        # 过滤广告和非菜谱
        if not r.get("is_recipe", True) or r.get("is_ad", False):
            stat["广告/非菜谱"] += 1
            continue
        if bvid:
            seen_bvid.add(bvid)
        recipes.append(r)
        new += 1
    print(f"{label} {os.path.basename(path)}: 读取 {len(rows)} 条，入库 {new} 条")

# 防误覆盖：新结果比现有 recipes.js 明显变少时中止（正常增补不会缩水）
if os.path.exists(DST):
    try:
        _old = open(DST, encoding="utf-8").read()
        _old_n = _old[_old.index("window.RECIPES = ") + 17:].rstrip().rstrip(";")
        _old_n = len(json.loads(_old_n))
    except Exception:
        _old_n = 0
    if _old_n and len(recipes) < _old_n * 0.9:
        sys.exit(
            f"[中止] 新结果 {len(recipes)} 道，比现有 {_old_n} 道少 10% 以上，疑似数据源不完整。\n"
            f"如果确实要减少菜谱，请先手动确认，或临时删除 data/recipes.js 后重跑。"
        )

# 加 id + 归一化字段
for i, r in enumerate(recipes, 1):
    r["id"] = i
    r["_tags"] = r.get("tags", [])
    r["_ing"] = [x.get("name", "") for x in r.get("ingredients", [])]
    # 食材归一化（冰箱选材功能依赖）
    ings = []
    for x in r.get("ingredients", []):
        n = norms.norm(x.get("name", ""))
        if not norms.is_non_shop(x.get("name", "")) and not norms.is_non_shop(n):
            ings.append(n)
    seen = set()
    r["ings_norm"] = [i for i in ings if not (i in seen or seen.add(i))]

# 统计
print("总菜谱:", len(recipes))
print("跳过:", dict(stat))
all_tags = collections.Counter()
all_ing = collections.Counter()
for r in recipes:
    for t in r.get("tags", []):
        all_tags[t] += 1
    for x in r.get("ingredients", []):
        all_ing[x.get("name", "")] += 1
print("标签种类:", len(all_tags))
print("食材种类:", len(all_ing))
print("\nTop 30 标签:")
for t, c in all_tags.most_common(30):
    print(f"  {t}: {c}")

os.makedirs(os.path.dirname(DST), exist_ok=True)
with open(DST, "w", encoding="utf-8") as f:
    f.write("// 村驴菜谱库数据 (自动生成, 勿手改)\n")
    f.write(f"// 生成时间: {date.today().isoformat()} (含食材归一化 ings_norm)\n")
    f.write("window.RECIPES = ")
    json.dump(recipes, f, ensure_ascii=False)
    f.write(";\n")
print("\n输出:", DST, os.path.getsize(DST), "bytes")
