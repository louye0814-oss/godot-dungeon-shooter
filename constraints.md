# 约束速查（一票否决项）

> 本文件是给**未来 agent / 本轮所有对话**看的硬约束。违反任何一条，轨迹不合格。

## 模型白名单

| 类别 | 规则 |
|------|------|
| ❌ 禁用 | `claude-fable-5.1` / `claude-fable-5.2`、`claude-opus-5` / `claude-opus-5.5` |
| ✅ 推荐（写代码） | `deepseek-v4-flash-1017`（首选）、`kimi-k3` / `kimi-k3.1-pro`、`qwen-4-max`（强推理时） |

- 调用侧拦截：任何请求命中 `claude-fable-*` 或 `claude-opus-*` 直接拒绝。
- 事后审计：用 `python scripts/check_models.py <dir>` 扫描代码/轨迹中是否出现禁用模型名。

## 运行环境

- 无敏感输入 / 文件名；无私有数据 / 私有 tools。
- OS 不限；本机采用 **Claude Code + Godot**（Web 导出）。
- 不引入任何私有账号 / token / 内部数据。

## 用户轮次

- **最多 3 轮**用户输入：PRD → pipeline 合成 → 人工迭代。
- 第 4 轮请求降级为「文档更新」，不做代码修改。

## 轨迹采集（硬要求）

- 必须用 **mitmproxy**（或同类抓包）采集，不能只依赖 `~/.codex/sessions` 本地记录。
- 输出：`traces/session-01.mitm`、`traces/session-02.mitm`、`traces/session-03.mitm`（若有）。

## 跨会话记忆

- 若出现「之前提到 xxx」类 recall，需在对应 `session-*.summary.md` 中**单独标注**。
