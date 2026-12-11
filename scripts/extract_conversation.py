#!/usr/bin/env python
"""从 mitmproxy 抓包文件里导出「合并对话 JSON」（user/assistant message）。

供交付核对：把 session-01/02/03.mitm 里发给 api.deepseek.com 的
Anthropic 兼容 /messages 请求体（含完整累积历史）与 SSE 响应里的
最终 assistant 回复，还原成一份可读的 user/assistant 对话。

用法（在 D:\\game 目录，用 mitmproxy 自带的 Python 跑）：
    ./tools/mitmproxy/extracted/mitmdump.exe -s scripts/extract_conversation.py

输出：traces/merged-conversation.json
"""
import json
import os
import sys

from mitmproxy import io

BASE = os.getcwd()
SESSIONS = [
    ("session-01", os.path.join(BASE, "traces", "session-01.mitm")),
    ("session-02", os.path.join(BASE, "traces", "session-02.mitm")),
    ("session-03", os.path.join(BASE, "traces", "session-03.mitm")),
]
OUT = os.path.join(BASE, "traces", "merged-conversation.json")


def _text_of(content):
    """把 message.content 规范化：返回 (text_blocks, 其他_blocks 列表)。"""
    if isinstance(content, str):
        return [content], []
    text, other = [], []
    for b in content:
        t = b.get("type")
        if t == "text":
            text.append(b.get("text", ""))
        else:
            other.append(b)
    return text, other


def normalize_message(msg):
    """把一条 message 转成 {role, content:[...]}，保留 text/thinking/tool_use/tool_result。"""
    role = msg.get("role")
    content = msg.get("content")
    out_blocks = []
    if isinstance(content, str):
        out_blocks.append({"type": "text", "text": content})
    elif isinstance(content, list):
        for b in content:
            t = b.get("type")
            if t == "text":
                out_blocks.append({"type": "text", "text": b.get("text", "")})
            elif t == "thinking":
                out_blocks.append({"type": "thinking", "text": b.get("thinking", b.get("text", ""))})
            elif t == "tool_use":
                out_blocks.append({
                    "type": "tool_use",
                    "name": b.get("name"),
                    "id": b.get("id"),
                    "input": b.get("input"),
                })
            elif t == "tool_result":
                out_blocks.append({
                    "type": "tool_result",
                    "tool_use_id": b.get("tool_use_id"),
                    "is_error": bool(b.get("is_error", False)),
                    "content": b.get("content"),
                })
            else:
                out_blocks.append(b)
    return {"role": role, "content": out_blocks}


def parse_sse_assistant(response_text):
    """从 Anthropic 兼容 SSE 流里还原最终 assistant 的 content blocks。"""
    blocks = {}   # index -> {type, ...}
    order = []
    for line in response_text.splitlines():
        if not line.startswith("data:"):
            continue
        data_str = line[5:].strip()
        if not data_str:
            continue
        try:
            d = json.loads(data_str)
        except (ValueError, TypeError):
            continue
        t = d.get("type")
        if t == "content_block_start":
            idx = d.get("index", 0)
            cb = d.get("content_block", {}) or {}
            cbt = cb.get("type")
            if cbt == "text":
                blocks[idx] = {"type": "text", "text": ""}
            elif cbt == "tool_use":
                blocks[idx] = {"type": "tool_use", "id": cb.get("id"), "name": cb.get("name"), "input": ""}
            elif cbt == "thinking":
                blocks[idx] = {"type": "thinking", "text": ""}
            else:
                blocks[idx] = {"type": cbt or "unknown", "text": ""}
            if idx not in order:
                order.append(idx)
        elif t == "content_block_delta":
            idx = d.get("index", 0)
            delta = d.get("delta", {}) or {}
            dt = delta.get("type")
            if idx not in blocks:
                blocks[idx] = {"type": dt, "text": ""}
                order.append(idx)
            if dt == "text_delta":
                blocks[idx]["text"] = blocks[idx].get("text", "") + delta.get("text", "")
            elif dt == "input_json_delta":
                blocks[idx]["input"] = blocks[idx].get("input", "") + delta.get("partial_json", "")
            elif dt == "thinking_delta":
                blocks[idx]["text"] = blocks[idx].get("text", "") + delta.get("thinking", "")
            elif dt == "signature_delta":
                blocks[idx]["signature"] = blocks[idx].get("signature", "") + delta.get("signature", "")

    result = []
    for idx in sorted(order):
        b = blocks[idx]
        if b["type"] == "tool_use":
            raw = b.get("input", "")
            try:
                inp = json.loads(raw) if raw else {}
            except (ValueError, TypeError):
                inp = raw
            result.append({"type": "tool_use", "id": b.get("id"), "name": b.get("name"), "input": inp})
        elif b["type"] == "thinking":
            result.append({"type": "thinking", "text": b.get("text", "")})
        elif b["type"] == "text":
            result.append({"type": "text", "text": b.get("text", "")})
        else:
            result.append(b)
    return result


def extract_session(session_id, path):
    if not os.path.isfile(path):
        return None
    final_flow = None
    best_n = -1
    with open(path, "rb") as fh:
        reader = io.FlowReader(fh)
        for flow in reader.stream():
            host = flow.request.pretty_host
            if "deepseek" not in host or "/messages" not in flow.request.path:
                continue
            if flow.response is None:
                continue
            try:
                req = json.loads(flow.request.get_text())
            except (ValueError, TypeError):
                continue
            n = len(req.get("messages", []))
            if n >= best_n:
                best_n = n
                final_flow = flow
    if final_flow is None:
        return {"session": session_id, "error": "no /messages flow found"}

    req = json.loads(final_flow.request.get_text())
    model = req.get("model")
    system = req.get("system")
    turns = [normalize_message(m) for m in req.get("messages", [])]

    # 追加最终 assistant 回复
    resp_text = final_flow.response.get_text()
    final_content = parse_sse_assistant(resp_text)
    if final_content:
        turns.append({"role": "assistant", "content": final_content})

    return {
        "session": session_id,
        "model": model,
        "system": system,
        "turns": turns,
        "n_turns": len(turns),
    }


def main():
    out = {
        "description": "从 mitmproxy 抓包 (session-01/02/03.mitm) 还原的合并对话，供交付核对。",
        "endpoint": "api.deepseek.com/anthropic/v1/messages (Anthropic 兼容)",
        "sessions": [],
    }
    for sid, path in SESSIONS:
        data = extract_session(sid, path)
        if data is None:
            print(f"[skip] {sid}: 文件不存在 {path}")
            continue
        out["sessions"].append(data)
        print(f"[ok] {sid}: model={data.get('model')} turns={data.get('n_turns')}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(f"[done] 写入 {OUT} ({os.path.getsize(OUT)} bytes)")
    sys.stdout.flush()
    os._exit(0)


main()
