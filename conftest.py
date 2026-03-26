"""
conftest.py — pytest 全局配置与自愈报告 Hook

_doc_warnings: 跨模块共享的文档不一致警告收集列表。
               test_petstore.py 从此处导入并写入，
               pytest_sessionfinish Hook 在会话结束时输出报告。
"""

# ── [S4] 文档不一致警告收集器（跨测试共享）────────────────
doc_warnings: list[str] = []


def pytest_sessionfinish(session, exitstatus):
    """测试会话结束后，汇总输出 DOC_MISMATCH 报告"""
    if not doc_warnings:
        return

    log_path  = "doc_mismatch_warnings.log"
    separator = "═" * 64
    lines = [
        "",
        separator,
        f"  [S4] 文档不一致报告：共 {len(doc_warnings)} 条 DOC_MISMATCH",
        separator,
        *[f"  {w}" for w in doc_warnings],
        separator,
        f"  详细日志已写入: {log_path}",
        separator,
    ]
    print("\n".join(lines))

    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(doc_warnings) + "\n")
