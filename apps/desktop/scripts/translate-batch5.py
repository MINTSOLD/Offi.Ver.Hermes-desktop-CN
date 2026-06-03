#!/usr/bin/env python3
"""批量翻译 Hermes Desktop - 最后一批"""
from pathlib import Path

SRC_DIR = Path(r"C:\Users\Administrator\AppData\Local\hermes\hermes-agent\apps\desktop\src")

TRANSLATIONS = [
    # MCP settings
    ("Reconnect the gateway before reloading MCP.", "重新加载 MCP 之前请重新连接网关。"),
    ("Gateway unavailable", "网关不可用"),
    ("MCP tools reloaded", "MCP 工具已重新加载"),
    ("New tool schemas apply to fresh turns.", "新工具模式将应用于新回合。"),
    ("MCP servers", "MCP 服务器"),
    ("New server", "新建服务器"),
    ("No MCP servers", "无 MCP 服务器"),
    ("Server JSON", "服务器 JSON"),

    # Model settings
    ("Web extract", "网页提取"),
    ("Session search", "会话搜索"),
    ("Skills hub", "技能中心"),
    ("Title gen", "标题生成"),
    ("Main model", "主模型"),

    # Clarify
    ("Other (type your answer)", "其他（输入你的答案）"),
    ("Type your answer…", "输入你的答案…"),

    # Assistant UI
    ("Loading session", "加载会话"),
    ("Editable checkpoint", "可编辑检查点"),
    ("Restore previous checkpoint", "恢复上一个检查点"),
    ("Restore next checkpoint", "恢复下一个检查点"),
    ("Send edited message", "发送编辑后的消息"),

    # Tool fallback
    ("Tool output", "工具输出"),
    ("Raw response", "原始响应"),

    # Image
    ("Rendering image", "渲染图片"),
    ("Image saved", "图片已保存"),
    ("Download started", "下载已开始"),
    ("Restart Hermes Desktop to use Save Image.", "重启 Hermes 桌面版以使用保存图片功能。"),

    # Pagination
    ("Go to previous page", "上一页"),
    ("Go to next page", "下一页"),

    # Sidebar
    ("Displays the mobile sidebar.", "显示移动端侧边栏。"),
    ("Toggle Sidebar", "切换侧边栏"),
]


def translate_file(file_path):
    if not file_path.exists():
        return False
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return False

    original = content
    changes = 0

    for english, chinese in TRANSLATIONS:
        for quote in ['"', "'", "`"]:
            old = quote + english + quote
            new = quote + chinese + quote
            if old in content:
                count = content.count(old)
                content = content.replace(old, new)
                changes += count

        jsx_old = ">" + english + "<"
        jsx_new = ">" + chinese + "<"
        if jsx_old in content:
            count = content.count(jsx_old)
            content = content.replace(jsx_old, jsx_new)
            changes += count

    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return changes
    return 0


files_to_translate = set()
for src_file in SRC_DIR.rglob('*.tsx'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)
for src_file in SRC_DIR.rglob('*.ts'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)

total_changes = 0
files_changed = 0
for file_path in sorted(files_to_translate):
    changes = translate_file(file_path)
    if changes > 0:
        files_changed += 1
        total_changes += changes
        print(f"  [{changes:3d} changes] {file_path.relative_to(SRC_DIR)}")

print()
print(f"Total: {total_changes} changes in {files_changed} files")
