"""mitmproxy 插件：脱敏请求头里的 Authorization / api-key / cookie。

用法（读入 -> 改 -> 写出新文件）：
  mitmdump -nr in.mitm -w out.mitm -s scripts/redact_auth.py

会替换所有请求头里的 Authorization、X-Api-Key、Cookie 值为 REDACTED，
并清空 request body 里疑似含密钥的字段（保守：只清 header，body 不动，
因为 DeepSeek 请求体是对话内容，不含密钥；密钥只在 header）。
"""
from mitmproxy import http

REDACTED = "REDACTED"


def requestheaders(flow: http.HTTPFlow) -> None:
    h = flow.request.headers
    for name in ("Authorization", "X-Api-Key", "Cookie", "x-api-key"):
        if name in h:
            h[name] = REDACTED


def request(flow: http.HTTPFlow) -> None:
    # 兜底：再确保一次（某些 addon 生命周期下 requestheaders 不触发）
    requestheaders(flow)
