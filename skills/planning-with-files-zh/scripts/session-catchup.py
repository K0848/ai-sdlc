#!/usr/bin/env python3
"""
planning-with-files 会话恢复脚本

分析上一个会话，查找在最后一次规划文件更新后未同步的上下文。
设计为在 SessionStart 时运行。

用法：python3 session-catchup.py [项目路径] [--runtime codex|claude]
"""

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

try:
    import orjson
except ImportError:
    orjson = None

PLANNING_FILES = ['.claude/task_plan.md', '.claude/progress.md', '.claude/findings.md', '.claude/changelog.md']
MIN_SESSION_BYTES = 5000


def json_loads(line: str) -> Optional[Dict[str, Any]]:
    """Prefer optional orjson while keeping the hook dependency-free."""
    try:
        if orjson is not None:
            data = orjson.loads(line)
        else:
            data = json.loads(line)
    except (ValueError, TypeError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


def normalize_for_compare(path_value: str) -> str:
    expanded = os.path.expanduser(path_value)
    try:
        return str(Path(expanded).resolve())
    except (OSError, ValueError):
        return os.path.abspath(expanded)


def normalize_path(project_path: str) -> str:
    """Normalize project path to match Claude Code's internal representation.

    Claude Code stores session directories using the Windows-native path
    (e.g., C:\\Users\\...) sanitized with separators replaced by dashes.
    Git Bash passes /c/Users/... which produces a DIFFERENT sanitized
    string. This function converts Git Bash paths to Windows paths first.
    """
    p = project_path

    # Git Bash / MSYS2: /c/Users/... -> C:/Users/...
    if len(p) >= 3 and p[0] == '/' and p[2] == '/':
        p = p[1].upper() + ':' + p[2:]

    # Resolve to absolute path to handle relative paths and symlinks
    try:
        resolved = str(Path(p).resolve())
        # On Windows, resolve() returns C:\Users\... which is what we want
        if os.name == 'nt' or '\\' in resolved:
            p = resolved
    except (OSError, ValueError):
        pass

    return p


def get_claude_project_dir(project_path: str) -> Path:
    """Resolve Claude Code's project-specific session storage path."""
    normalized = normalize_path(project_path)

    # Claude Code's sanitization: replace path separators and : with -
    sanitized = normalized.replace('\\', '-').replace('/', '-').replace(':', '-')
    sanitized = sanitized.replace('_', '-')
    # Strip leading dash if present (Unix absolute paths start with /)
    if sanitized.startswith('-'):
        sanitized = sanitized[1:]

    return Path.home() / '.claude' / 'projects' / sanitized


def get_sessions_sorted(project_dir: Path) -> List[Path]:
    """Get all session files sorted by modification time (newest first)."""
    sessions = list(project_dir.glob('*.jsonl'))
    main_sessions = [s for s in sessions if not s.name.startswith('agent-')]
    return sorted(main_sessions, key=safe_stat_mtime, reverse=True)


def safe_stat_mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def is_substantial_session(session: Path) -> bool:
    try:
        return session.stat().st_size > MIN_SESSION_BYTES
    except OSError:
        return False


def read_codex_meta(session_file: Path) -> Optional[Dict[str, Any]]:
    """Read the first session_meta; later meta records may be copied parent context."""
    try:
        with open(session_file, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                data = json_loads(line)
                if not data or data.get('type') != 'session_meta':
                    continue
                payload = data.get('payload')
                return payload if isinstance(payload, dict) else None
    except OSError:
        return None
    return None


def codex_thread_id(value: Any) -> Optional[UUID]:
    if not isinstance(value, str):
        return None
    try:
        thread_id = UUID(value)
    except ValueError:
        return None
    return thread_id if str(thread_id) == value.lower() else None


def previous_codex_session(project_path: str, current: UUID) -> Optional[Path]:
    codex_home = Path(os.getenv('CODEX_HOME') or '~/.codex').expanduser()
    sessions_dir = Path(os.getenv('CODEX_SESSIONS_DIR') or codex_home / 'sessions').expanduser()
    project = Path(normalize_for_compare(project_path))
    sessions = sorted(sessions_dir.rglob('rollout-*.jsonl'), key=safe_stat_mtime, reverse=True)
    for session in sessions:
        meta = read_codex_meta(session)
        if not meta:
            continue
        thread_id = codex_thread_id(meta.get('id'))
        if not thread_id or thread_id == current:
            continue
        source = meta.get('source')
        if not isinstance(source, str) or not source.strip() or source.lower() == 'subagent':
            continue
        cwd = meta.get('cwd')
        if not isinstance(cwd, str) or not Path(cwd).is_absolute():
            continue
        # 即使会话很短、没有规划更新，也不能用更早的会话代替它。
        if Path(normalize_for_compare(cwd)) == project:
            return session
    return None


def parse_session_messages(session_file: Path) -> List[Dict[str, Any]]:
    """Parse all messages from a session file, preserving order."""
    messages = []
    with open(session_file, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f):
            data = json_loads(line)
            if data is not None:
                data['_line_num'] = line_num
                messages.append(data)
    return messages


def planning_file_from_path(path_value: Any) -> Optional[str]:
    if not isinstance(path_value, str):
        return None
    normalized = path_value.replace('\\', '/')
    for pf in PLANNING_FILES:
        if normalized.endswith(pf):
            return pf
    return None


def codex_planning_update(payload: Dict[str, Any], project: Path) -> Optional[str]:
    """Use Codex's structured apply_patch result instead of parsing tool text."""
    if payload.get('type') != 'patch_apply_end' or payload.get('success') is not True:
        return None
    changes = payload.get('changes')
    if not isinstance(changes, dict):
        return None
    # 绝对路径和相对路径都必须指向本项目根目录下的规划文件。
    paths = {Path(os.path.normpath(project / path.replace('\\', '/'))) for path in changes}
    return next((pf for pf in PLANNING_FILES if project / pf in paths), None)


def find_last_planning_update(
    messages: List[Dict[str, Any]], codex_project: Optional[Path] = None
) -> Tuple[int, Optional[str]]:
    """
    Find the last time a planning file was written/edited.
    Returns (line_number, filename) or (-1, None) if not found.
    """
    last_update_line = -1
    last_update_file = None

    for msg in messages:
        line_num = msg.get('_line_num')
        if not isinstance(line_num, int):
            continue
        msg_type = msg.get('type')

        if codex_project is not None:
            payload = msg.get('payload')
            if msg_type == 'event_msg' and isinstance(payload, dict):
                planning_file = codex_planning_update(payload, codex_project)
                if planning_file:
                    last_update_line = line_num
                    last_update_file = planning_file
        elif msg_type == 'assistant':
            content = msg.get('message', {}).get('content', [])
            if isinstance(content, list):
                for item in content:
                    if item.get('type') == 'tool_use':
                        tool_name = item.get('name', '')
                        tool_input = item.get('input', {})
                        if not isinstance(tool_input, dict):
                            tool_input = {}

                        if tool_name in ('Write', 'Edit'):
                            planning_file = planning_file_from_path(tool_input.get('file_path', ''))
                            if planning_file:
                                last_update_line = line_num
                                last_update_file = planning_file

    return last_update_line, last_update_file


def text_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ''
    return '\n'.join(
        item.get('text', '')
        for item in content
        if isinstance(item, dict) and isinstance(item.get('text'), str)
    )


def report_codex_catchup(project_path: str) -> None:
    current = codex_thread_id(os.getenv('CODEX_THREAD_ID', '').strip())
    if current is None:
        print('[planning-with-files] Codex 未核实，缺少完整的当前会话 ID')
        return
    session = previous_codex_session(project_path, current)
    if not session:
        print('[planning-with-files] Codex 未核实，未找到同项目的上一主会话')
        return

    print(f'[planning-with-files] Codex 上一主会话：{session.stem}')
    try:
        messages = parse_session_messages(session)
    except OSError:
        print('未核实，无法读取会话')
        return
    line, filename = find_last_planning_update(messages, Path(normalize_for_compare(project_path)))
    if line < 0:
        print('未核实，未找到本项目规划文件的成功更新记录')
        return

    # 恢复线索只提供定位与计数，不回放历史消息或命令。
    message_count = tool_count = 0
    for msg in messages:
        if msg['_line_num'] <= line or msg.get('type') != 'response_item':
            continue
        payload = msg.get('payload')
        if not isinstance(payload, dict):
            continue
        if payload.get('type') == 'message' and payload.get('role') in ('user', 'assistant'):
            message_count += 1
        elif payload.get('type') in ('function_call', 'custom_tool_call'):
            tool_count += 1
    print(f'最后规划更新：{filename}（JSONL 第 {line + 1} 行）')
    print(f'更新后消息：{message_count}，工具调用：{tool_count}')


def extract_messages_after(messages: List[Dict[str, Any]], after_line: int) -> List[Dict[str, Any]]:
    """Extract conversation messages after a certain line number."""
    result = []
    for msg in messages:
        line_num = msg.get('_line_num')
        if not isinstance(line_num, int) or line_num <= after_line:
            continue

        msg_type = msg.get('type')
        is_meta = msg.get('isMeta', False)

        if msg_type == 'user' and not is_meta:
            content = text_content(msg.get('message', {}).get('content', ''))

            if content:
                if content.startswith(('<local-command', '<command-', '<task-notification')):
                    continue
                if len(content) > 20:
                    result.append({'role': 'user', 'content': content, 'line': line_num})

        elif msg_type == 'assistant':
            msg_content = msg.get('message', {}).get('content', '')
            text = text_content(msg_content)
            tool_uses = []

            if isinstance(msg_content, list):
                for item in msg_content:
                    if isinstance(item, dict) and item.get('type') == 'tool_use':
                        tool_name = item.get('name', '')
                        tool_input = item.get('input', {})
                        if not isinstance(tool_input, dict):
                            tool_input = {}
                        if tool_name == 'Edit':
                            tool_uses.append(f"Edit: {tool_input.get('file_path', 'unknown')}")
                        elif tool_name == 'Write':
                            tool_uses.append(f"Write: {tool_input.get('file_path', 'unknown')}")
                        elif tool_name == 'Bash':
                            cmd = tool_input.get('command', '')[:80]
                            tool_uses.append(f"Bash: {cmd}")
                        else:
                            tool_uses.append(f"{tool_name}")

            if text or tool_uses:
                result.append({
                    'role': 'assistant',
                    'content': text[:600] if text else '',
                    'tools': tool_uses,
                    'line': line_num
                })

    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('project_path', nargs='?', default=os.getcwd())
    # 两个宿主的安装目录可能链接到同一位置，必须保留调用时的逻辑路径。
    entry = Path(__file__).absolute()
    codex_home = Path(os.getenv('CODEX_HOME') or '~/.codex').expanduser().absolute()
    is_codex = '/.codex/' in entry.as_posix().lower() or codex_home / 'skills' in entry.parents
    parser.add_argument('--runtime', choices=('codex', 'claude'), default='codex' if is_codex else 'claude')
    args = parser.parse_args()
    project_path = args.project_path

    # Check if planning files exist (indicates active task)
    has_planning_files = any(
        Path(project_path, f).exists() for f in PLANNING_FILES
    )
    if not has_planning_files:
        if args.runtime == 'codex':
            print('[planning-with-files] Codex 未核实，未找到项目规划文件')
        return

    if args.runtime == 'codex':
        report_codex_catchup(project_path)
        return

    # Find a substantial previous session
    target_session = None
    for session in get_sessions_sorted(get_claude_project_dir(project_path)):
        if not is_substantial_session(session):
            continue
        target_session = session
        break

    if not target_session:
        return

    messages = parse_session_messages(target_session)
    last_update_line, last_update_file = find_last_planning_update(messages)

    # No planning updates in the target session; skip catchup output.
    if last_update_line < 0:
        return

    # Only output if there's unsynced content
    messages_after = extract_messages_after(messages, last_update_line)

    if not messages_after:
        return

    # Output catchup report
    print("\n[planning-with-files] 检测到会话恢复")
    print(f"上一个会话：{target_session.stem}")
    print("运行环境：claude")

    print(f"最后规划更新：{last_update_file} at message #{last_update_line}")
    print(f"未同步消息：{len(messages_after)}")

    print("\n--- 未同步的上下文 ---")
    for msg in messages_after[-15:]:
        if msg['role'] == 'user':
            print(f"用户：{msg['content'][:300]}")
        else:
            if msg.get('content'):
                print(f"CLAUDE: {msg['content'][:300]}")
            if msg.get('tools'):
                print(f"  工具：{', '.join(msg['tools'][:4])}")

    print("\n--- 建议 ---")
    print("1. 运行：git diff --stat")
    print("2. 读取：.claude/task_plan.md、.claude/progress.md、.claude/findings.md")
    print("3. 根据上述上下文更新规划文件")
    print("4. 继续执行任务")


if __name__ == '__main__':
    main()
