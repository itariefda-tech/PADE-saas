"""Minimal stdio MCP server for Meta Instagram Graph API (v21.0).

Supports evaluating (profile, posts, insights), managing (comments),
and publishing (image/reel via public URL) for Creator/Business accounts.
"""

import json
import os
import sys
import time
from typing import Any

import requests

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def _creds() -> tuple[str, str]:
    user_id = os.environ.get("INSTAGRAM_USER_ID", "").strip()
    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "").strip()
    if not user_id or not token or "YOUR_" in user_id or "YOUR_" in token:
        raise ValueError(
            "INSTAGRAM_USER_ID dan INSTAGRAM_ACCESS_TOKEN belum diisi di mcp_config.json."
        )
    return user_id, token


def _get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    resp = requests.get(f"{GRAPH_BASE}/{path.lstrip('/')}", params=params, timeout=30)
    data = resp.json()
    if not resp.ok or "error" in data:
        raise RuntimeError(json.dumps(data.get("error", data), ensure_ascii=False))
    return data


def _post(path: str, data_payload: dict[str, Any]) -> dict[str, Any]:
    resp = requests.post(f"{GRAPH_BASE}/{path.lstrip('/')}", data=data_payload, timeout=60)
    data = resp.json()
    if not resp.ok or "error" in data:
        raise RuntimeError(json.dumps(data.get("error", data), ensure_ascii=False))
    return data


def tool_ig_get_profile(_args: dict[str, Any]) -> dict[str, Any]:
    uid, token = _creds()
    return _get(
        uid,
        {
            "fields": "id,username,name,biography,followers_count,follows_count,media_count",
            "access_token": token,
        },
    )


def tool_ig_list_posts(args: dict[str, Any]) -> dict[str, Any]:
    uid, token = _creds()
    limit = max(1, min(int(args.get("limit", 10)), 25))
    return _get(
        f"{uid}/media",
        {
            "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count",
            "limit": limit,
            "access_token": token,
        },
    )


def tool_ig_get_post_insights(args: dict[str, Any]) -> dict[str, Any]:
    _, token = _creds()
    media_id = str(args["media_id"]).strip()
    metrics = args.get("metrics", "reach,saved,shares,likes,comments,total_interactions")
    return _get(
        f"{media_id}/insights",
        {"metric": metrics, "access_token": token},
    )


def tool_ig_list_comments(args: dict[str, Any]) -> dict[str, Any]:
    _, token = _creds()
    media_id = str(args["media_id"]).strip()
    return _get(
        f"{media_id}/comments",
        {
            "fields": "id,text,username,timestamp,like_count",
            "access_token": token,
        },
    )


def tool_ig_reply_comment(args: dict[str, Any]) -> dict[str, Any]:
    _, token = _creds()
    comment_id = str(args["comment_id"]).strip()
    message = str(args["message"]).strip()
    return _post(
        f"{comment_id}/replies",
        {"message": message, "access_token": token},
    )


def tool_ig_publish_post(args: dict[str, Any]) -> dict[str, Any]:
    uid, token = _creds()
    caption = str(args.get("caption", ""))
    media_type = str(args.get("media_type", "IMAGE")).upper()
    media_url = str(args["media_url"]).strip()

    payload: dict[str, Any] = {"caption": caption, "access_token": token}
    if media_type == "REELS":
        payload["media_type"] = "REELS"
        payload["video_url"] = media_url
    else:
        payload["image_url"] = media_url

    container = _post(f"{uid}/media", payload)
    creation_id = container["id"]

    # Poll container status for videos/Reels before publishing
    for _ in range(20):
        status = _get(creation_id, {"fields": "status_code", "access_token": token})
        code = status.get("status_code")
        if code in ("FINISHED", None):
            break
        if code == "ERROR":
            raise RuntimeError(f"Container processing failed: {status}")
        time.sleep(3)

    published = _post(
        f"{uid}/media_publish",
        {"creation_id": creation_id, "access_token": token},
    )
    return {"creation_id": creation_id, "published": published}


TOOLS = [
    {
        "name": "ig_get_profile",
        "description": "Ambil ringkasan profil Instagram Creator/Business (username, bio, followers, jumlah post).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "ig_list_posts",
        "description": "Ambil daftar postingan Instagram terbaru beserta caption, like, komentar, dan permalink.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Jumlah postingan (1-25, default 10)."}
            },
        },
    },
    {
        "name": "ig_get_post_insights",
        "description": "Ambil metrik performa/insights untuk satu media_id Instagram (reach, saved, shares, dll).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "media_id": {"type": "string", "description": "ID media postingan Instagram."},
                "metrics": {"type": "string", "description": "Daftar metrik dipisah koma."},
            },
            "required": ["media_id"],
        },
    },
    {
        "name": "ig_list_comments",
        "description": "Ambil daftar komentar pada suatu postingan Instagram.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "media_id": {"type": "string", "description": "ID media postingan Instagram."}
            },
            "required": ["media_id"],
        },
    },
    {
        "name": "ig_reply_comment",
        "description": "Balas komentar tertentu di postingan Instagram.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "comment_id": {"type": "string", "description": "ID komentar yang akan dibalas."},
                "message": {"type": "string", "description": "Isi balasan komentar."},
            },
            "required": ["comment_id", "message"],
        },
    },
    {
        "name": "ig_publish_post",
        "description": "Terbitkan postingan foto (IMAGE) atau Reels (REELS) ke Instagram menggunakan URL publik.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "media_type": {"type": "string", "enum": ["IMAGE", "REELS"]},
                "media_url": {"type": "string", "description": "URL publik (https) ke file gambar/video."},
                "caption": {"type": "string", "description": "Caption dan hashtag postingan."},
            },
            "required": ["media_url", "caption"],
        },
    },
]

DISPATCH = {
    "ig_get_profile": tool_ig_get_profile,
    "ig_list_posts": tool_ig_list_posts,
    "ig_get_post_insights": tool_ig_get_post_insights,
    "ig_list_comments": tool_ig_list_comments,
    "ig_reply_comment": tool_ig_reply_comment,
    "ig_publish_post": tool_ig_publish_post,
}


def _send(obj: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        if method == "notifications/initialized" or req_id is None:
            continue

        if method == "initialize":
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "instagram-graph-mcp", "version": "1.0.0"},
                    },
                }
            )
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            name = params.get("name", "")
            args = params.get("arguments") or {}
            fn = DISPATCH.get(name)
            if not fn:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
                            "isError": True,
                        },
                    }
                )
                continue
            try:
                out = fn(args)
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(out, indent=2, ensure_ascii=False)}],
                            "isError": False,
                        },
                    }
                )
            except Exception as exc:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Error: {exc}"}],
                            "isError": True,
                        },
                    }
                )
        else:
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )


if __name__ == "__main__":
    main()
