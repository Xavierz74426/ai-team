# ai-team — PLAN.md
目标：每天产出 1 条 1 分钟原创搞笑漫剧（以《奶茶店老板是只猫》第 2 集为第一单）
总负责人：人（手机下指令、做验收）
分工（按旗哥视频那套）：
- Codex：规划 + 终审。先出 6 段分镜大纲，最后审一遍，决定能不能发。
- Claude：执行，接替 WorkBuddy。按 output/plan.md 的 6 段大纲写每段完整执行稿（画面提示词、台词、音效、转场），保留笑点；只执行，不规划、不终审。
- WorkBuddy：已停用，不再承担执行任务。
- Muse：监工。每 10 分钟查一次 Claude 进度，做第一轮交叉审查，把问题记在 output/review.md 里。
流程：
1. 人在 Muse 下指令 → Muse 写 PLAN.md 推到 GitHub
2. Codex 读 PLAN.md，出分镜大纲 → 写回 GitHub
3. 调度者在 /Users/ruibin/ai-team 下运行 claude --print，由 Claude 按 output/plan.md 执行，完整产出写到 output/claude-execution-ep2.md
4. Muse 每 10 分钟检查 output/，做第一轮审查
5. Codex 做第二次交叉审查
6. 人在手机上验收，决定发不发
第一单：2026-12-01《奶茶店老板是只猫》第 2 集
- 主题：猫老板涨价，顾客抗议，猫用新品“鱼汤奶茶”征服全场
- 要求：搞笑、每段 10 秒、共 6 段、60 秒、不要现代穿帮以外的元素
