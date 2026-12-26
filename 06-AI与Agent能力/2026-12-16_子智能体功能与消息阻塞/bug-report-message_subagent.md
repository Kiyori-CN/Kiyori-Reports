# Kiyori 子智能体 `message_subagent` 永久 "currently running" 缺陷报告

> 来源：对话内实测（2026-xx）。用途：交给 Codex / 维护者做源码级修复。
> 所有结论均来自实际工具调用返回，非推测；推测部分已明确标注为「假设」。

## 1. 一句话问题

`mode="continuable"` 的子智能体在**已经 `completed`** 之后，`message_subagent` 仍然稳定报
`Subagent <id> is currently running; wait or interrupt it before sending another message.`，
导致「可续聊」能力 100% 不可用。对外状态（`check_subagent` 显示 completed）与调度器内部
「是否在跑」的判断不一致。

## 2. 最小复现

```
1. spawn_subagent(mode="continuable", wait=true, prompt="回答 Apple，最后输出 ROUND1=OK")
     → 返回 status: "completed"，output: "Apple\nROUND1=OK"          ✅ 正常
2. message_subagent(subagent_id=<同上>, wait=true, prompt="翻译成法语")
     → error: "Subagent <id> is currently running; wait or interrupt it before sending another message."
3. check_subagent(subagent_id=<同上>)
     → status: "completed"，output 完整，duration_ms: 2202             ❗ 与第 2 步自相矛盾
```

### 观测记录（两次独立复现）

| 子智能体 | 创建方式 | 第 1 轮结果 | 第 2 轮 message_subagent |
|---|---|---|---|
| `bg-worker` (794edbee-23a0-4016-a690-1ece8a4d195b) | continuable + `wait=false`（后台） | completed, 2^20=1048576 | ❌ currently running |
| `chat-tester` (afd1b215-d060-469e-b74e-41151af7ee07) | continuable + `wait=true`（同步） | completed, Apple / ROUND1=OK | ❌ currently running |

两次都**立即**报错（不是"稍等就好"）。后续重试同样报错。

## 3. 已排除的干扰项（对照实验）

| 尝试 | 结果 | 结论 |
|---|---|---|
| 等 20s 后重试 | 仍报错 | 不是启动竞态 / 短暂过渡态 |
| 先 `interrupt_subagent` → 返回 `{interrupted:true, status:"cancelled"}` → 再 message | 仍报错 | **中断路径也没有释放锁/标记** |
| 换一个全新 continuable 子智能体再测 | 同样报错 | 不是某个实例脏数据 |
| 对 `one_shot` 子智能体发消息 | 报 `is one_shot and cannot receive follow-up messages` | 该校验分支本身是对的 → 问题局限在 "running" 判定 |

## 4. 根因假设（需源码确认）

优先级从高到低：

1. **运行标记未清除**：记录里存在 `running`/`busy` 之类的持久字段，子智能体结束时没写回；
   或 `finally` 分支漏了（异常/取消路径尤其常见）。`check_subagent` 读的是 `status` 快照所以显示
   completed，`message_subagent` 读的是另一个 `isRunning` 标志位 → 两套真相。
2. **判定条件写反 / 写宽**：例如 `if (status !== 'idle')` 或把 `completed` 当成"非空闲"，
   导致完成即"忙"。
3. **active-handle 集合只增不减**：`Map<id, Handle>` 在结束回调里没 `delete`，于是永远命中"正在跑"。
4. **后台/取消路径未收敛**：`wait=false` 与 `interrupt` 都走独立分支，未执行统一的收敛收尾。

## 5. 给 Codex 的定位入口

直接全局搜索报错原文（最省时）：

```
is currently running; wait or interrupt it before sending another message
is one_shot and cannot receive follow-up messages
```

命中点就是守卫函数。检查：

- 守卫读的状态字段 vs `check_subagent` 序列化时读的字段 是否同一个；
- 子智能体主循环（同步/后台/取消/异常）的所有出口是否都在同一处清理该字段；
- `interrupt_subagent` 是否也走同一个清理函数。

## 6. 建议修复方向

- 单一真相源：把「是否在跑」合并为一个由调度器维护的运行时 state（如 `idle | running | done | cancelled`），
  `check_subagent` 与 `message_subagent` 读同一份；删掉冗余布尔位。
- 用 `try/finally`（或 `defer`）保证任何出口都收敛；interrupt 先置取消再等收尾，再允许新消息。
- `message_subagent` 的守卫改成「状态 == running 且 有活跃句柄」双条件，避免陈旧标记永久阻塞。
- 若确实需要排队，可把报错升级为「入队」而不是硬失败（可选增强）。

## 7. 回归测试清单（修完必过）

1. continuable + wait=true → completed → `message_subagent` 成功，且第 2 轮能引用第 1 轮内容（上下文连续）。
2. continuable + wait=false（后台）→ check 收割 completed → `message_subagent` 成功。
3. 运行中发消息 → 报错（保留，属于正确行为）。
4. interrupt 一个运行中的 continuable → 之后再 `message_subagent`，预期成功或给出明确「已取消」语义，不得永久 currently running。
5. one_shot → message_subagent 仍报 `is one_shot ...`。
6. 连续 3 轮续聊，验证历史累积不丢。
7. 并发 5 个 continuable，逐个续聊，验证互不串状态。

## 8. 顺带发现（低优先级，非阻塞）

- `check_subagent` 首轮返回的 `usage` 常为 `0/0`，后续才出现真实 token 数（如 8174/303）→ 统计延迟补写，建议在完成时同步落账。
- `manage_conversation_plan(goal_status="completed")` 传参未生效，目标仍为 ACTIVE（任务列表已 7/8 resolved）→ 疑似该字段被忽略或写回丢失。
- `fork_subagent` 能继承到 `spawn_subagent` 派发的记录与本轮结论，但看不到更早的原始工具返回体（仅摘要级），属可接受范围，仅备注。
