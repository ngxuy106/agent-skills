"""
BẢNG CẤU HÌNH GHOST TYPER (USER CONFIG)
Ban co the tuy y mo tep nay de tinh chinh toc do, ty le go sai theo y muon!
"""

# 1. Ti le go nham roi bam Backspace sua lai (0.0 = tat, 0.05 = 5%, 0.08 = 8%)
TYPO_RATE = 0.05

# 2. Toc do go ky tu thuong (giay)
CHAR_DELAY_MIN = 0.08
CHAR_DELAY_MAX = 0.20

# 3. Do tre khi go ky tu dac biet (#, <, >, {, }, [, ], ;, *, &)
SPECIAL_CHAR_DELAY_MIN = 0.25
SPECIAL_CHAR_DELAY_MAX = 0.45

# 4. Do tre khi go dau cach (space)
SPACE_DELAY_MIN = 0.06
SPACE_DELAY_MAX = 0.12

# 5. Khoang thoi gian nhan ra go sai truoc khi bam Backspace (giay)
TYPO_RECOGNIZE_MIN = 0.25
TYPO_RECOGNIZE_MAX = 0.42

# 6. Do tre suy nghi o dau moi dong lenh (giay)
LINE_THINKING_MIN = 0.35
LINE_THINKING_MAX = 0.85
