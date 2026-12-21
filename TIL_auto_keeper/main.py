import tkinter as tk
from tkinter import messagebox, scrolledtext
from datetime import datetime
from pathlib import Path


# =========================
# 1. 기본 설정
# =========================

BASE_DIR = Path.home() / "Documents" / "TIL_Memo"

BASE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

KEYWORD_FILE = BASE_DIR / "keywords.txt"


def get_today():
    return datetime.now().strftime("%Y-%m-%d")


today = get_today()

keywords = []


# =========================
# 2. 날짜 변경 확인
# =========================

def check_date():

    global today

    current_date = get_today()

    if today != current_date:

        today = current_date

        keywords.clear()

        keyword_list.delete(0, tk.END)

        load_keywords()


# =========================
# 3. 키워드 저장
# =========================

def save_keyword():

    check_date()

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

    keyword_list.insert(
        tk.END,
        keyword
    )

    with open(
        KEYWORD_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{today}|{keyword}\n"
        )

    keyword_entry.delete(0, tk.END)

    keyword_entry.focus_set()


# =========================
# 4. 저장된 키워드 불러오기
# =========================

def load_keywords():

    if not KEYWORD_FILE.exists():
        return

    with open(
        KEYWORD_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            line = line.strip()

            if "|" not in line:
                continue

            date, keyword = line.split("|", 1)

            if date == today and keyword not in keywords:

                keywords.append(keyword)

                keyword_list.insert(
                    tk.END,
                    keyword
                )


# =========================
# 5. 키워드 삭제
# =========================

def delete_keyword():

    check_date()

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

    messagebox.showinfo(
        "삭제 완료",
        f"'{keyword}' 키워드를 삭제했습니다."
    )


# =========================
# 6. TIL 자동 생성
# =========================

def generate_til():

    check_date()

    if not keywords:

        messagebox.showwarning(
            "알림",
            "키워드를 먼저 입력해주세요."
        )

        return

    existing_content = result_text.get(
        "1.0",
        tk.END
    ).strip()

    if existing_content:

        overwrite = messagebox.askyesno(
            "확인",
            "기존 TIL 내용이 있습니다.\n"
            "새로운 초안을 생성하시겠습니까?"
        )

        if not overwrite:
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

    result_text.delete(
        "1.0",
        tk.END
    )

    result_text.insert(
        tk.END,
        til
    )

    messagebox.showinfo(
        "완료",
        "TIL 초안이 생성되었습니다!"
    )


# =========================
# 7. TIL 파일 저장
# =========================

def save_til():

    check_date()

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

    # 기존 파일 확인
    if file_path.exists():

        overwrite = messagebox.askyesno(
            "파일 확인",
            "오늘 작성한 TIL 파일이 있습니다.\n"
            "덮어쓰시겠습니까?"
        )

        if not overwrite:
            return

    try:

        file_path.write_text(
            content + "\n",
            encoding="utf-8"
        )

        messagebox.showinfo(
            "저장 완료",
            f"TIL 파일이 저장되었습니다!\n\n{file_path}"
        )

    except OSError as error:

        messagebox.showerror(
            "저장 오류",
            f"파일을 저장하지 못했습니다.\n{error}"
        )


# =========================
# 8. GUI 화면 생성
# =========================

root = tk.Tk()

root.title("📚 TIL 자동 작성 프로그램")

root.geometry("800x750")

root.minsize(600, 550)


# 제목
title_label = tk.Label(
    root,
    text="📚 TIL 자동 작성 프로그램",
    font=("Arial", 18, "bold")
)

title_label.pack(pady=15)


# 키워드 입력 안내
keyword_label = tk.Label(
    root,
    text="오늘 공부한 키워드를 입력하세요",
    font=("Arial", 12)
)

keyword_label.pack(pady=5)


# 키워드 입력창
keyword_entry = tk.Entry(
    root,
    width=50,
    font=("Arial", 12)
)

keyword_entry.pack(pady=5)


# 키워드 저장 버튼
save_button = tk.Button(
    root,
    text="키워드 저장",
    command=save_keyword,
    width=20
)

save_button.pack(pady=5)


# Enter 키로 저장
keyword_entry.bind(
    "<Return>",
    lambda event: save_keyword()
)


# 키워드 목록 제목
list_label = tk.Label(
    root,
    text="오늘 저장한 키워드",
    font=("Arial", 12, "bold")
)

list_label.pack(pady=5)


# 키워드 목록
keyword_list = tk.Listbox(
    root,
    width=60,
    height=6
)

keyword_list.pack(pady=5)


# 키워드 삭제 버튼
delete_button = tk.Button(
    root,
    text="선택한 키워드 삭제",
    command=delete_keyword,
    width=20
)

delete_button.pack(pady=5)


# TIL 초안 생성 버튼
generate_button = tk.Button(
    root,
    text="📝 TIL 초안 생성",
    command=generate_til,
    width=25
)

generate_button.pack(pady=10)


# TIL 작성 영역 제목
result_label = tk.Label(
    root,
    text="TIL 작성 및 수정",
    font=("Arial", 12, "bold")
)

result_label.pack(pady=5)


# TIL 작성창
result_text = scrolledtext.ScrolledText(
    root,
    width=85,
    height=15,
    font=("Arial", 10),
    wrap=tk.WORD
)

result_text.pack(
    padx=15,
    pady=5,
    fill=tk.BOTH,
    expand=True
)


# TIL 저장 버튼
save_til_button = tk.Button(
    root,
    text="💾 TIL 파일 저장",
    command=save_til,
    width=25
)

save_til_button.pack(pady=15)


# =========================
# 9. 프로그램 시작
# =========================

load_keywords()

keyword_entry.focus_set()

root.mainloop()

def extract_keywords():

    check_date()

    # 작성한 TIL 내용 가져오기
    content = result_text.get(
        "1.0",
        tk.END
    ).strip()

    if not content:
        messagebox.showwarning(
            "알림",
            "먼저 공부한 내용을 작성해주세요."
        )
        return

    found_keywords = []

    # 글에서 키워드 찾기
    for keyword in AUTO_KEYWORDS:

        if keyword.lower() in content.lower():

            # 이미 등록된 키워드는 제외
            if keyword not in keywords:

                found_keywords.append(keyword)

    # 키워드 자동 등록
    for keyword in found_keywords:

        keywords.append(keyword)

        keyword_list.insert(
            tk.END,
            keyword
        )

        with open(
            KEYWORD_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                f"{today}|{keyword}\n"
            )

    messagebox.showinfo(
        "자동 추출 완료",
        f"{len(found_keywords)}개의 키워드를 추가했습니다.\n\n"
        + ", ".join(found_keywords)
    )

    # TIL 초안 생성 버튼

    # 자동 키워드 추출 버튼

extract_button = tk.Button(
    root,
    text="🔍 키워드 자동 추출",
    command=extract_keywords,
    width=25
)

extract_button.pack(pady=5)
