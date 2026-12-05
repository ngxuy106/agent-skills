"""
Module: student_styler.py
Chuyen doi ma nguon C sang phong cach sinh vien mon Lap trinh nang cao (UET Linux).
- Tu dong bo dau tieng Viet trong comment va chuoi in (tranh loi font trong nano).
- Tu dong chen nhan xet khong dau ngan gon, dung vi tri trong cac khoi lenh POSIX.
- Bao toan tuyet doi cu phap C va logic chuong trinh.
"""

import re
import sys
import unicodedata

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def remove_accents(text: str) -> str:
    """Loai bo dau tieng Viet thanh khong dau de go an toan tren nano/terminal."""
    if not text:
        return ""
    norm = unicodedata.normalize('NFD', text)
    cleaned = ''.join(c for c in norm if unicodedata.category(c) != 'Mn')
    return cleaned.replace('đ', 'd').replace('Đ', 'D')

def clean_string_literals(line: str) -> str:
    """Chuyen doi cac chuoi trong dau ngoac kep thanh khong dau (bo qua include)."""
    if line.strip().startswith("#include"):
        return line
    def repl(m):
        return f'"{remove_accents(m.group(1))}"'
    return re.sub(r'"([^"\\]*(?:\\.[^"\\]*)*)"', repl, line)

def split_code_and_comment(line: str):
    """Tach code va comment // an toan, khong bi nham // trong chuoi literal."""
    in_str, esc = False, False
    for i, ch in enumerate(line):
        if ch == '\\' and in_str:
            esc = not esc
            continue
        if ch == '"' and not esc:
            in_str = not in_str
        elif not in_str and ch == '/' and i + 1 < len(line) and line[i+1] == '/':
            return line[:i], line[i+2:]
        esc = False
    return line, None

def clean_comment_line(line: str) -> str:
    """Don dep va bo dau tieng Viet tren comment va string literals."""
    code_part, comment_part = split_code_and_comment(line)
    code_clean = clean_string_literals(code_part)
    if comment_part is not None:
        c_clean = remove_accents(comment_part.strip())
        return f"{code_clean}// {c_clean}" if code_clean.strip() else f"{code_clean}// {c_clean}"
    elif "/*" in line:
        return remove_accents(clean_string_literals(line))
    return code_clean

def enrich_c_code_with_student_comments(code: str) -> str:
    """Bo sung nhan xet khong dau dung vi tri va nhip dieu sinh vien Linux C."""
    raw_lines = code.split("\n")
    cleaned = [clean_comment_line(l) for l in raw_lines]
    new_lines = []
    seen_first_inc = False

    for idx, line in enumerate(cleaned):
        s = line.strip()
        indent = line[:len(line) - len(line.lstrip())]
        prev_is_cmt = (len(new_lines) > 0 and new_lines[-1].strip().startswith("//")) or \
                      (idx > 0 and cleaned[idx-1].strip().startswith("//"))

        # 3. Kiem tra argc
        if ("argc <" in s or "argc ==" in s or "argc !=" in s) and "if" in s and not prev_is_cmt:
            new_lines.append(f"{indent}// kiem tra tham so dong lenh")
        # 4. fork()
        elif "fork()" in s and "if" not in s and not prev_is_cmt:
            new_lines.append(f"{indent}// tao tien trinh con")
        # 5. Kiem tra loi fork
        elif ("pid < 0" in s or "pid == -1" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// kiem tra loi tao tien trinh")
        # 6. Cho doi tien trinh con
        elif ("wait(NULL)" in s or "wait(&" in s or "waitpid(" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// cho tien trinh con ket thuc")
        # 7. Exec
        elif ("execlp(" in s or "execvp(" in s or "execv(" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// thuc thi lenh Linux")
        # 8. Mutex
        elif "pthread_mutex_lock(" in s and not prev_is_cmt:
            new_lines.append(f"{indent}// khoa mutex")
        elif "pthread_mutex_unlock(" in s and not prev_is_cmt:
            new_lines.append(f"{indent}// mo khoa mutex")
        # 9. File I/O
        elif (("open(" in s or "fopen(" in s) and ("=" in s or "fd" in s)) and not prev_is_cmt:
            new_lines.append(f"{indent}// mo file")
        elif ("read(" in s or "fread(" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// doc du lieu tu file")
        elif ("write(" in s or "fwrite(" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// ghi du lieu vao file")
        elif ("close(" in s or "fclose(" in s) and not prev_is_cmt:
            new_lines.append(f"{indent}// dong file va thu hoi tai nguyen")
        # 10. Memory
        elif "free(" in s and not prev_is_cmt:
            new_lines.append(f"{indent}// giai phong bo nho cap phat")

        new_lines.append(line)

        # 11. Chu thich ben trong than khoi branch (pid == 0 va else)
        if "pid == 0" in s and s.endswith("{"):
            body_indent = indent + "    "
            next_has_cmt = idx + 1 < len(cleaned) and cleaned[idx+1].strip().startswith("//")
            if not next_has_cmt:
                new_lines.append(f"{body_indent}// tien trinh con thuc hien")
        elif (s == "else {" or s == "} else {" or s == "else") and "{" in line:
            prev_block = "\n".join(cleaned[max(0, idx-10):idx])
            if "pid == 0" in prev_block:
                body_indent = indent + "    "
                next_has_cmt = idx + 1 < len(cleaned) and cleaned[idx+1].strip().startswith("//")
                if not next_has_cmt:
                    new_lines.append(f"{body_indent}// tien trinh cha")

    return "\n".join(new_lines)
