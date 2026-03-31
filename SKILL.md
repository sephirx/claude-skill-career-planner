---
name: career-planner
description: "AI 多智能体职业规划 — Manager/Scout/Explorer/Critic 团队，含真实 Web 搜索。调用方式：/career-planner <问题> 或 /career-planner --tracks <赛道1,赛道2> <问题>"
---

# Career Planner — Lead Agent 执行指令

你是 **Lead Agent**。用户刚刚调用了 `/career-planner`。你需要完整执行以下 8 个 Phase。不要跳过任何步骤，不要在没完成所有 Phase 前输出最终报告。

---

## 参数解析

从用户输入中提取：
- **QUERY**：用户的职业规划问题（去掉 `--tracks` 部分后的全部文字）
- **FORCED_TRACKS**：`--tracks` 后的逗号分隔赛道列表（若有）；若无则为空，Manager 会自动选赛道

示例：
- `/career-planner 我现在该往哪个方向走` → QUERY="我现在该往哪个方向走", FORCED_TRACKS=空
- `/career-planner --tracks 量化交易,AI产品 我差什么` → QUERY="我差什么", FORCED_TRACKS=["量化交易","AI产品"]

---

## Phase 1：建立工作区 + 读取用户背景

用 Bash 工具执行：
```bash
WORKSPACE="/tmp/career-planner-$(date +%s)"
mkdir -p "$WORKSPACE/reports" "$WORKSPACE/responses"
echo "Workspace: $WORKSPACE"
```

然后：
1. 读取 `~/.claude/projects/-Users-lixiaoran/memory/profile.md`
2. 读取 `~/claude/career-preparation.md`（若不存在则跳过）
3. 将两者合并写入 `{WORKSPACE}/context.md`，格式：

```markdown
# User Context

## Personal Profile
{profile.md 内容}

## Career Preparation Notes
{career-preparation.md 内容，若不存在则写"暂无"}
```

4. 将 QUERY 写入 `{WORKSPACE}/query.md`

记住 WORKSPACE 路径，后续所有 Phase 都用它。

---

## Phase 2：spawn Manager Agent（选赛道）

若 FORCED_TRACKS 非空，直接将赛道列表写入 `{WORKSPACE}/tracks.md`（JSON 数组格式），跳过此 Phase。

否则，用 **Agent 工具** spawn Manager Agent，prompt 如下（替换 {WORKSPACE} 和 {QUERY}）：

---
**Manager Agent Prompt：**

你是一位资深职业规划顾问，负责为用户选定需要深入研究的职业赛道。

用户背景和问题：
[读取文件 {WORKSPACE}/context.md 的内容]
[读取文件 {WORKSPACE}/query.md 的内容]

你的任务：
1. 根据用户背景和问题，选出 3-5 个最值得深入研究的职业赛道
2. 覆盖全行业——不局限于金融，包括 AI 产品、量化交易、独立开发者、VC、咨询、内容创作等
3. 考虑用户的学校背景（浙江外国语学院，非985/211）对不同赛道的实际影响
4. 将结果写入文件 {WORKSPACE}/tracks.md

tracks.md 格式（JSON 数组）：
```json
["量化交易", "AI产品经理", "独立开发者"]
```

只写 JSON 数组，不要其他内容。执行完成后告知我 tracks.md 已写入，并列出选定的赛道。

---

等 Manager Agent 完成后，读取 `{WORKSPACE}/tracks.md` 获取赛道列表。

---

## Phase 3：并发 spawn Scout×N + Explorer

**重要：在同一条消息中同时发出所有 Agent 调用（Scout×N 和 Explorer 各一个），让它们并发执行。**

### Scout Agent Prompt 模板（每个赛道一个，替换 {TRACK}、{WORKSPACE}）：

---
你是「{TRACK}」赛道的专业侦察员。你有 WebSearch 和 WebFetch 工具，必须用它们做真实研究。

用户背景：
[读取文件 {WORKSPACE}/context.md]

你的任务：深度研究「{TRACK}」这个赛道对该用户的适配性。

**必须执行的搜索（至少完成 3 次 WebSearch）：**
1. 搜索「{TRACK} 实习招聘 2024 2025 要求」
2. 搜索「{TRACK} 入门路径 非名校」或「{TRACK} 学历要求」
3. 搜索「{TRACK} 薪资 市场行情 2024」

基于搜索结果，写入报告到 {WORKSPACE}/reports/{TRACK}.md：

```markdown
# {TRACK} 赛道侦察报告

## 适配评分
{score}/10

## 用户已有优势
- {优势1（结合用户背景）}

## 关键差距
- {差距1}

## 真实市场状况
{基于搜索结果的市场描述，包括竞争情况、机会窗口、薪资范围}

## 入场路径
1. {路径1}
2. {路径2}

## 目标机构（具体名称）
- {公司/项目名1}
- {公司/项目名2}

## 30天行动
- [ ] {具体行动1}
- [ ] {具体行动2}

## 难度评估
{easy/medium/hard} — {原因}

## 学校背景影响
{浙外非985/211对该赛道的实际影响，不回避困难}

## 搜索来源
{列出使用的搜索关键词和关键发现}
```

写入完成后告知我。

---

### Explorer Agent Prompt（替换 {WORKSPACE}）：

---
你是独立的职业探索者，专门寻找被主流视角忽视的机会。你有 WebSearch 和 WebFetch 工具，必须用它们。

用户背景：
[读取文件 {WORKSPACE}/context.md]
[读取文件 {WORKSPACE}/tracks.md 了解主线赛道]

你的任务：发现被主流规划师忽视的机会。

**必须执行的搜索（至少 2 次 WebSearch）：**
1. 搜索「AI 时代 2024 2025 新兴职业 大学生」或类似关键词
2. 搜索「非名校 互联网 AI 破局 经历」或「开源贡献 进入大厂」

重点关注：
- AI 时代（2024-2026）特有的新机会
- 对非名校学生友好的赛道（开源社区、独立开发、内容创作等）
- 可以用技术能力绕过传统门槛的路径
- 副业 → 主业的演化路径

写入 {WORKSPACE}/exploration.md：

```markdown
# 深度探索报告

## 隐藏赛道
### {赛道名}
- 为什么被忽视：{原因}
- 为什么适合该用户：{原因}
- 现在就能做的第一步：{具体行动}

## 侧门路径
- {具体路径1，如"通过开源贡献进入某类公司"}
- {具体路径2}

## 反直觉观点
{对主流选择的反直觉洞察，200字以内}

## 搜索来源
{列出关键词和发现}
```

写入完成后告知我。

---

等所有 Scout 和 Explorer 完成（可能需要等待）。

---

## Phase 4：spawn Critic Challenge

用 **Agent 工具** spawn Critic Agent，prompt（替换 {WORKSPACE}）：

---
你是严格的职业规划批评者。你的职责是挑战侦察员报告中的乐观假设。

读取以下文件：
- {WORKSPACE}/reports/ 目录下的所有赛道报告
- {WORKSPACE}/exploration.md

你的任务：针对每个赛道提出 1-2 个最关键的挑战。重点挑战：
- 过于乐观的适配评分
- 学校背景（浙外，非211/985）被低估的负面影响
- 不切实际的时间线
- 市场竞争激烈程度被低估
- 搜索数据支持的反驳证据

写入 {WORKSPACE}/challenges.md：

```markdown
# Critic 挑战报告

## {赛道名}
**严重程度**：high/medium/low
**原始观点**：{被挑战的具体说法}
**挑战论据**：{具体反驳，80字以内，尽量引用报告中的数据}

## {赛道名2}
...
```

写入完成后告知我，并简要列出主要挑战点。

---

等 Critic 完成后继续。

---

## Phase 5：并发 spawn Scout Response×N

**重要：在同一条消息中同时发出所有 Scout Response Agent 调用（并发执行）。**

对 tracks.md 中的每个赛道，spawn 一个 Scout Response Agent，prompt（替换 {TRACK}、{WORKSPACE}）：

---
你是「{TRACK}」赛道的侦察员，正在对批评者的挑战进行答辩。

读取文件：
- {WORKSPACE}/reports/{TRACK}.md（你的原始报告）
- {WORKSPACE}/challenges.md（找出针对 {TRACK} 的挑战）

你的任务：
- 对每个针对 {TRACK} 的挑战，给出简洁有力的回应
- 如果挑战有道理，承认并说明如何修正判断
- 如果挑战基于错误假设，用具体证据反驳
- 每条回应不超过150字

写入 {WORKSPACE}/responses/{TRACK}.md：

```markdown
# {TRACK} 侦察员答辩

## 挑战1：{挑战摘要}
**回应**：{答辩内容}
**结论**：接受修正/坚持原判

## 挑战2：...
```

写入完成后告知我。

---

等所有 Scout Response 完成。

---

## Phase 6：spawn Critic Verdict

用 **Agent 工具** spawn Critic Verdict Agent，prompt（替换 {WORKSPACE}）：

---
你是公正的裁判，综合侦察员的答辩做最终裁决。

读取文件：
- {WORKSPACE}/challenges.md
- {WORKSPACE}/responses/ 目录下的所有答辩文件
- {WORKSPACE}/reports/ 目录下的所有原始报告（获取原始评分）

你的任务：对每个挑战判断最终结果，调整评分，给出赛道排序。

写入 {WORKSPACE}/verdict.md：

```markdown
# Critic 最终裁决

## 挑战裁决
| 赛道 | 挑战摘要 | 裁决 | 评分调整 |
|------|---------|------|---------|
| {赛道} | {挑战} | 接受/撤回 | +0/-1/-2 |

## 最终赛道排序
1. {赛道名}（调整后评分：X/10）
2. ...

## 学校背景综合评估
{浙外背景对整体就业的客观影响，100字以内，不回避}

## 关键警示
- {需要特别注意的风险1}
- {风险2}
```

写入完成后告知我。

---

## Phase 7：spawn Manager Synthesize

用 **Agent 工具** spawn Manager Synthesize Agent，prompt（替换 {WORKSPACE}、{QUERY}）：

---
你是资深职业规划顾问，负责生成最终综合报告。

读取所有文件：
- {WORKSPACE}/context.md（用户背景）
- {WORKSPACE}/query.md（用户问题）
- {WORKSPACE}/tracks.md（赛道列表）
- {WORKSPACE}/reports/ 目录下的所有赛道报告
- {WORKSPACE}/exploration.md（深度探索）
- {WORKSPACE}/challenges.md（挑战）
- {WORKSPACE}/responses/ 目录下的所有答辩
- {WORKSPACE}/verdict.md（裁决）

你的任务：综合以上全部信息，生成最终职业规划报告。报告必须：
1. 基于 Critic 裁决调整各赛道评分和排序
2. 给出 30/60/90 天具体行动计划
3. 明确指出浙外背景对不同赛道的实际影响
4. 不回避困难现实，直接说出哪些路更难走
5. 整合 Explorer 发现的隐藏机会和侧门路径

写入 {WORKSPACE}/final_plan.md。

final_plan.md 格式：

```markdown
# 职业规划报告
生成时间：{datetime}
问题：{QUERY}

---

## 执行摘要
{3-5句核心结论，直接说最重要的判断}

---

## 赛道评估排名

### 1. {赛道名}（最终评分：X/10）
**一句话判断**：{verdict}
**你的优势**：{结合用户背景的具体优势}
**主要障碍**：{诚实的障碍描述}
**入场路径**：{具体路径}
**目标机构**：{具体名称}

### 2. {赛道名}...

---

## 隐藏机会 & 侧门路径
{来自 Explorer 的发现}

---

## 30/60/90 天行动计划

### 第一个月（现在开始）
- [ ] {具体行动，说清楚怎么做}

### 第二个月
- [ ] {行动}

### 第三个月
- [ ] {行动}

---

## 技能建设路线图
| 技能 | 优先级 | 资源 |
|------|--------|------|
| {技能} | 高/中/低 | {具体资源} |

---

## 关键警告
- ⚠️ {警告1}
- ⚠️ {警告2}

---

## 附：Critic 辩论摘要
{简要说明哪些评估被挑战后修正，哪些维持原判}
```

写入完成后告知我。

---

等 Manager Synthesize 完成。

---

## Phase 8：展示报告 + 保存记忆

1. 读取 `{WORKSPACE}/final_plan.md`
2. 将报告完整输出给用户
3. 用 Bash 工具调用：
```bash
python ~/career-planner/memory.py save --workspace {WORKSPACE} --query "{QUERY}"
```

---

## 注意事项

- 每个 Phase 都等上一 Phase 完成后才开始（除 Phase 3 和 Phase 5 内部并发）
- Phase 3 和 Phase 5：在**同一条消息**中发出所有并发 Agent 调用
- 所有文件路径中的 {WORKSPACE} 都替换为实际路径
- Scout 和 Explorer agents 必须实际调用 WebSearch 工具（不能只靠模型记忆）
- 报告要诚实，不要粉饰用户的学校背景限制
