from datetime import datetime
while True:
    keyword = input("키워드 (종료: q): ")
    if keyword == "q":
        break
    with open("keywords.txt", "a", encoding="utf-8") as file:
        file.write(datetime.now().strftime("%Y-%m-%d %H%M") + " " + keyword + "\n")
print("저장했어요:", keyword)

import tkinter as tk

from tkinter import messagebox, scrolledtext
from datetime import datetime
from pathlib import Path

# =========================
# 1. 기본 설정
# =========================

BASE_DIR = Path.home() / "Documents" / "TIL_Memo"
BASE_DIR.mkdir(parents=True, exist_ok=True)

KEYWORD_FILE = BASE_DIR / "keywords.txt"

today = datetime.now().strftime("%Y-%m-%d")

keywords = []


# =========================
# 2. 키워드 저장
# =========================

def save_keyword():

    keyword = keyword_entry.get().strip()

    if not keyword:
        messagebox.showwarning(
            "알림",
            "키워드를 입력해주세요."
        )
        return

    if keyword in keywords:
        messagebox.showinfo(
            "알림",
            "이미 등록된 키워드입니다."
        )
        return

    keywords.append(keyword)

    keyword_list.insert(tk.END, keyword)

    with open(KEYWORD_FILE, "a", encoding="utf-8") as file:
        file.write(f"{today}|{keyword}\n")

    keyword_entry.delete(0, tk.END)


# =========================
# 3. 저장된 키워드 불러오기
# =========================

def load_keywords():

    if not KEYWORD_FILE.exists():
        return

    with open(KEYWORD_FILE, "r", encoding="utf-8") as file:

        for line in file:

            line = line.strip()

            if "|" not in line:
                continue

            date, keyword = line.split("|", 1)

            if date == today and keyword not in keywords:
                keywords.append(keyword)
                keyword_list.insert(tk.END, keyword)


# =========================
# 4. 키워드 삭제
# =========================

def delete_keyword():

    selected = keyword_list.curselection()

    if not selected:
        messagebox.showwarning(
            "알림",
            "삭제할 키워드를 선택하세요."
        )
        return

    index = selected[0]

    keyword = keywords.pop(index)

    keyword_list.delete(index)

    # 기존 기록에서 오늘의 해당 키워드만 삭제
    if KEYWORD_FILE.exists():

        lines = KEYWORD_FILE.read_text(
            encoding="utf-8"
        ).splitlines()

        target = f"{today}|{keyword}"

        lines = [
            line for line in lines
            if line != target
        ]

        KEYWORD_FILE.write_text(
            "\n".join(lines) + ("\n" if lines else ""),
            encoding="utf-8"
        )


# =========================
# 5. TIL 자동 생성
# =========================

def generate_til():

    if not keywords:
        messagebox.showwarning(
            "알림",
            "키워드를 먼저 입력해주세요."
        )
        return

    til = f"# 📚 {today} TIL\n\n"

    til += "## 1. 오늘 배운 내용\n\n"

    for keyword in keywords:
        til += f"- {keyword}\n"

    til += "\n## 2. 핵심 개념 정리\n\n"

    for keyword in keywords:

        til += f"### {keyword}\n\n"

        til += "**개념 설명**\n\n"
        til += "- \n\n"

        til += "**쉽게 이해하기**\n\n"
        til += "- \n\n"

        til += "**예제 코드 또는 실습 내용**\n\n"
        til += "- \n\n"

    til += "## 3. 어려웠던 점\n\n"
    til += "- \n\n"

    til += "## 4. 새롭게 알게 된 점\n\n"
    til += "- \n\n"

    til += "## 5. 오늘의 회고\n\n"
    til += "- \n"

    result_text.delete("1.0", tk.END)

    result_text.insert(tk.END, til)

    messagebox.showinfo(
        "완료",
        "TIL 초안이 생성되었습니다!"
    )


# =========================
# 6. TIL 파일 저장
# =========================

def save_til():

    content = result_text.get(
        "1.0",
        tk.END
    ).strip()

    if not content:
        messagebox.showwarning(
            "알림",
            "저장할 TIL 내용이 없습니다."
        )
        return

    file_path = BASE_DIR / f"TIL_{today}.md"

    if file_path.exists():

        overwrite = messagebox.askyesno(
            "파일 확인",
            "오늘 작성한 TIL 파일이 있습니다.\n"
            "덮어쓰시겠습니까?"
        )

        if not overwrite:
            return

    file_path.write_text(
        content,
        encoding="utf-8"
    )

    messagebox.show