# 村驴菜谱库 🍳

把 B站美食UP主「村驴」的保姆级教程整理成可搜索的文字菜谱库。

**在线直接用（推荐，始终最新）**：<https://landscapelr.github.io/cunlv-menu/> —— 手机 / 电脑浏览器打开即可，无需下载或安装。

**离线单文件**：到 [Releases](https://github.com/Landscapelr/cunlv-menu/releases/latest) 下载 `cunlv-menu-standalone.html`（约 1.9MB，零依赖，双击即用，也可传到手机浏览器打开）。

**仓库源码**：`index.html` + `data/recipes.js`（纯静态，无需服务器、无需联网；直接下载 `index.html` 时需要连同 `data/` 目录一起保留）。

## 本次改动（相对上游原仓库）

**核心：把 `data/recipes.js` 和 `index.html` 合并成单个 HTML 文件——合并后的 HTML 可以单独打开**（双击直接运行，也可传到手机浏览器打开），不需要服务器、不需要联网、不需要任何构建工具。

| 文件 | 改动 | 说明 |
|---|---|---|
| `build_standalone.py` | 新增 | 把 `data/recipes.js` 内联进 `index.html` 的 `<script src="data/recipes.js">` 位置，输出 `dist/cunlv-menu-standalone.html`（约 1.9MB，可单独打开） |
| `data/recipe_db_extra.jsonl` | 新增 | 补充菜谱源数据：59 条 = 53 道菜谱 + 6 条广告，字段与上游 `recipe_db.jsonl` 完全一致 |
| `update_data.py` | 修改 | 主库 + 补充库两层数据源，按 `video_bvid` 去重（主库优先）；广告按 `is_ad` 过滤；主库缺失时中止，避免误覆盖现有菜谱 |
| `data/recipes.js` | 重新生成 | 菜谱 318 → 371 道（+53） |
| `README.md` | 修改 | 补充数据来源、合并与单文件构建说明 |
| `.gitignore` | 修改 | 忽略 `dist/`（单文件构建产物） |

## 功能一览

- 🔍 搜索：菜名 / 食材 / 标签 即时过滤
- 🏷️ 分类（三组可叠加）：荤素（荤/素）· 食材（蛋/内脏/鱼/虾蟹贝/牛羊肉/鸡鸭/猪肉/豆制品/米面）· 做法（炒/炖/蒸/炸/凉拌/汤煲/空气炸锅/面点）
- 🍽️ 份量换算：弹窗内 0.5x~3x 按钮，食材用量自动按比例缩放（含括号约重、分数换算），原值灰色小字保留
- 🔄 材料替代：内置 40+ 常见食材替代方案（辣鲜露→生抽+香醋+辣椒油、藤椒油→花椒油等），食材表直接提示
- ⭐ 收藏：卡片右上角或弹窗内点星收藏，工具条「❤️ 我的收藏」一键过滤；收藏自动存 localStorage（关页重开还在），底部可导出/导入 JSON 备份
- 🧊 冰箱选材：点选/输入冰箱里有的材料，一键算出能做的菜——分三档「✅材料齐全 / 🟡缺1样 / 🔵缺2样」，缺啥直接告诉你；「常备调料我都有」开关默认开启
- 🎲 今天吃什么：随机推荐一道菜
- 点卡片看完整菜谱：食材表（精确到克）+ 步骤 + 村驴叮嘱 + 原视频链接

## 数据

- 当前收录：**371 道菜**（过滤广告/无效条目后）
  - 上游主库 318 道 + 本仓库补充库 53 道
- 数据文件：`data/recipes.js`（自动生成，勿手改）
- 每道菜含 `ings_norm` 归一化食材（手枪鸡腿→鸡腿、五花肉馅→肉馅），供冰箱选材精确匹配
- 数据来源：
  - 上游管道与主库：https://github.com/Ryder-MHumble/Cunlv-Skill （MIT License）
  - 补充库 `data/recipe_db_extra.jsonl`：按上游同一套字段与流程补齐其未收录的视频，字段格式与上游完全一致

## 更新数据

数据有两层来源，脚本会按 `video_bvid` 合并去重（**主库优先**——上游以后补齐了同一条，本地补充条目自动失效）：

| 来源 | 文件 | 说明 |
|---|---|---|
| 主库 | 上游 `references/recipe_db.jsonl` | 默认读 `../Cunlv-Skill/references/recipe_db.jsonl` |
| 补充库 | `data/recipe_db_extra.jsonl` | 本仓库维护，补充上游尚未收录的视频 |

```bash
# 方式一：指定上游 JSONL 路径
python update_data.py /path/to/recipe_db.jsonl

# 方式二：默认读取 ../Cunlv-Skill/references/recipe_db.jsonl（上游项目 clone 在相邻目录）
python update_data.py
```

脚本会重新生成 `data/recipes.js`。归一化规则在 `norms.py`（update_data.py 与 enrich_data.py 共用，改规则只需改一处）。
只给现有数据补归一化字段可运行 `python enrich_data.py`。

### 单文件 HTML（手机直接用）

**把 `data/recipes.js` 和 `index.html` 合并成一个 HTML 文件**——合并后的 HTML 可以单独打开：

```bash
python build_standalone.py                 # 输出 dist/cunlv-menu-standalone.html
python build_standalone.py out.html        # 指定输出路径
```

它把 `<script src="data/recipes.js">` 内联进 HTML，产出一个约 1.9MB、零外部依赖的单文件：
**双击这个 HTML 即可直接运行**，也可以发到手机用浏览器打开（或作为附件离线保存），功能和 `index.html` 完全一致。

- **在线版**：本仓库 `main` 已开启 GitHub Pages（<https://landscapelr.github.io/cunlv-menu/>），每次更新推送到 `main` 后自动同步，无需重新下载；`data/recipes.js` 的更新会实时反映到在线页面。
- **离线版**：单文件产物不提交进 git（避免仓库历史膨胀），改为作为 **[Releases](https://github.com/Landscapelr/cunlv-menu/releases/latest)** 附件发布，固定下载地址：
  `https://github.com/Landscapelr/cunlv-menu/releases/latest/download/cunlv-menu-standalone.html`（每次发版会更新为最新菜品版本）。

### 补充库是怎么来的

`data/recipe_db_extra.jsonl` 的每一条都按上游同一流程产出：

1. 枚举 UP 主空间视频，与上游主库对照，找出未收录的条目
2. 无官方字幕 → 下载音频 → ASR 转写（当前使用 SiliconFlow 的 ASR，整段转写不分片）
3. 按上游 `references/recipe_db.jsonl` 的字段结构人工结构化：`dish_name / description / ingredients / steps / tips / tags`
4. 广告（标题含「广：」或整条为产品带货）同样保留完整步骤，但打上 `is_ad: true`，**构建时过滤**——与上游处理方式一致

上游 `scripts/update_recipes.py` 走的是 ZGCI（`hub.zgci.org` + `~/.hermes/.zgci_key`）做 ASR 和 glm 结构化，
本仓库补充库改用可替换的 ASR 后端，字段与产物格式保持一致，因此上游愿意接收时可以直接把内容并入主库。

## 版权与合规声明（请先阅读）

本项目涉及两层内容，版权归属不同，请务必区分：

| 内容 | 版权归属 | 许可情况 |
|---|---|---|
| 网页代码、脚本、数据管道（index.html / norms.py / update_data.py 等） | 本项目作者 | MIT License，自由使用 |
| 菜谱文字整理（data/recipes.js） | 整理自 B站UP主「村驴」的视频教程，**版权归村驴所有** | 未经村驴本人授权 |
| 上游数据管道（Ryder-MHumble/Cunlv-Skill） | 上游项目作者 | MIT License（允许再分发，需保留声明） |

**风险提示（诚实说明）**：
- 菜谱文字是本项目对村驴视频教程内容的结构化整理，属于**未经授权的衍生整理**。上游项目（Cunlv-Skill）以同样方式存在，但严格来说村驴或其版权方有权提出异议。
- 本项目已尽力降低风险：**非商业用途**、每条菜谱**保留原视频链接**（引导用户观看原视频）、README 与 LICENSE 中**明示版权归属与致谢**。
- 若村驴本人或版权方提出异议，本项目将**立即下架相关数据**。请勿将本项目用于任何商业场景。

**对本项目使用者**：请仅用于个人学习参考。做菜前建议以原视频为准（每条菜谱底部都有「▶️ 看原视频教程」按钮）。

## AI 参与说明

本项目由 **Hermes Agent（AI 助手）与人类协作完成**，分工如下：

- **人类（项目发起人）**：需求规划、功能验收、测试反馈
- **AI（Hermes Agent）**：网页 UI/交互实现、数据管道编写、食材归一化引擎（norms.py）、菜谱数据增强（ings_norm）、份量换算/材料替代/收藏/冰箱选材等全部功能代码

菜谱内容版权归原作者所有（见上），AI 仅参与代码与数据处理，不拥有任何内容版权。

## 致谢

- 感谢 B站UP主 **村驴**（https://space.bilibili.com/417298480）创作的优质保姆级美食教程——她才是真正教做饭的人
- 感谢 **Ryder-MHumble/Cunlv-Skill** 提供的开源数据管道与结构化菜谱数据（MIT License）
- 感谢 **Hermes Agent**（Nous Research）辅助完成本项目全部代码开发
