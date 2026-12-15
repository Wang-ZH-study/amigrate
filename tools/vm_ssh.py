#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""VM SSH 主机自动选择：优先显式配置，其次 ic618，最后回退 ic618-local。

背景：`~/.ssh/config` 里 `ic618` 可能被改成指向另一台电脑（端口转发），
本机 VM 反而是 `ic618-local`。工具里写死别名会误判"VM 不可达"。

用法：
    from vm_ssh import host, ssh_run
    h = host()          # 返回当前可达的主机别名
    ok, out = ssh_run("hostname")
"""
from __future__ import annotations

import os
import subprocess

__all__ = ["host", "ssh_run", "scp_target", "hosts"]

_CANDIDATES = [h for h in (os.environ.get("AMIGRATE_SSH", ""), "ic618", "ic618-local") if h]
_HAS_WINDOW_FLAGS = os.name == "nt"
_SUBKW = {"creationflags": 0x08000000} if _HAS_WINDOW_FLAGS else {}
_cached: str | None = None


def hosts() -> list[str]:
    return list(_CANDIDATES)


def _probe(h: str) -> bool:
    try:
        p = subprocess.run(
            ["ssh", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=3",
             "-o", "BatchMode=yes", h, "echo ok"],
            capture_output=True, text=True, timeout=10, **_SUBKW)
        return p.returncode == 0 and "ok" in (p.stdout or "")
    except Exception:  # noqa: BLE001
        return False


def host() -> str:
    """当前可达的 SSH 主机别名（带缓存）。"""
    global _cached
    if _cached:
        return _cached
    for h in _CANDIDATES:
        if _probe(h):
            _cached = h
            return h
    _cached = _CANDIDATES[0] if _CANDIDATES else "ic618"
    return _cached


def ssh_run(cmd: str, timeout: int = 180) -> tuple[int, str]:
    h = host()
    p = subprocess.run(
        ["ssh", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=8", "-o", "BatchMode=yes",
         h, cmd],
        capture_output=True, text=True, timeout=timeout, **_SUBKW)
    out = p.stdout or ""
    if p.returncode != 0:
        out += "\n" + (p.stderr or "")
    return p.returncode, out


def scp_target(path: str) -> str:
    """把本地路径变成 scp 目标：<host>:<path>。"""
    return f"{host()}:{path}"