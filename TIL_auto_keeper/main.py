# 버튼추가 4차수정

import tkinter as tk
from tkinter import messagebox, scrolledtext
from datetime import datetime
from pathlib import Path

import os
import threading

from anthropic import Anthropic
from pydantic import BaseModel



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

    # =========================
# 키워드 모두 제거
# =========================

def clear_all_keywords():

    check_date()

    if not keywords:
        messagebox.showinfo(
            "알림",
            "삭제할 키워드가 없습니다."
        )
        return

    confirm = messagebox.askyesno(
        "전체 삭제 확인",
        "오늘 저장한 모든 키워드를 삭제하시겠습니까?"
    )

    if not confirm:
        return

    try:
        # 오늘 날짜의 키워드만 파일에서 제거
        if KEYWORD_FILE.exists():

            lines = KEYWORD_FILE.read_text(
                encoding="utf-8"
            ).splitlines()

            remaining = [
                line for line in lines
                if not line.startswith(f"{today}|")
            ]

            KEYWORD_FILE.write_text(
                "\n".join(remaining)
                + ("\n" if remaining else ""),
                encoding="utf-8"
            )

    except OSError as error:
        messagebox.showerror(
            "삭제 오류",
            f"키워드를 삭제하지 못했습니다.\n{error}"
        )
        return

    # 화면과 메모리에 저장된 키워드 제거
    keywords.clear()
    keyword_list.delete(0, tk.END)

    messagebox.showinfo(
        "삭제 완료",
        "오늘의 모든 키워드를 삭제했습니다."
    )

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

def extract_ai_keywords():
    messagebox.showinfo(
        "Claude 연결 테스트",
        "Claude 버튼이 정상적으로 연결되었습니다!"
    )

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

# 키워드 모두 제거 버튼
clear_button = tk.Button(
    root,
    text="🗑 키워드 모두 제거",
    command=clear_all_keywords,
    width=25,
    bg="#DC2626",
    fg="white"
)

clear_button.pack(pady=5)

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
    height=10,
    font=("Arial", 10),
    wrap=tk.WORD
)

result_text.pack(
    padx=15,
    pady=5,
    fill=tk.BOTH,
    expand=False
)

# TIL 저장 버튼
save_til_button = tk.Button(
    root,
    text="💾 TIL 파일 저장",
    command=save_til,
    width=25
)

# Claude AI 키워드 추출 버튼
extract_button = tk.Button(
    root,
    text="🤖 Claude AI 키워드 추출",
    command=extract_ai_keywords,
    width=30,
    bg="#4F46E5",
    fg="white"
)

extract_button.pack(pady=5)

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

# =========================
# AI 키워드 추출 결과 형식
# =========================

class KeywordResult(BaseModel):
    keywords: list[str]


# =========================
# AI 키워드 자동 추출
# =========================
    check_date()

    # 1. 작성한 내용 가져오기
    content = result_text.get("1.0", tk.END).strip()

    if not content:
        messagebox.showwarning(
            "알림",
            "분석할 공부 내용을 먼저 작성해주세요."
        )
        return

    # 2. API 키 확인
    if not os.getenv("ANTHROPIC_API_KEY"):
        messagebox.showerror(
            "API 오류",
            "Claude API 키가 설정되지 않았습니다."
        )
        return

    try:
        extract_button.config(state=tk.DISABLED)
        root.update_idletasks()

        # 3. Claude AI 연결
        client = Anthropic(timeout=30.0)

        # 4. 작성한 내용 분석
        response = client.messages.parse(
            model="claude-haiku-5-5",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": f"""
너는 개발 공부 내용을 정리하는 AI야.

다음 글을 읽고 핵심 학습 키워드를 추출해줘.

규칙:
1. 중요한 개발 개념을 3~8개 추출해.
2. 중복되는 개념은 하나로 합쳐.
3. 너무 일반적인 단어는 제외해.
4. 글의 핵심 주제를 반영해.
5. 실제로 공부한 내용과 관련된 키워드만 추출해.

학습 내용:
{content}
"""
                }
            ],
            output_format=KeywordResult
        )

        # 5. AI 분석 결과 가져오기
        result = response.parsed_output

        if result is None:
            raise ValueError("AI 분석 결과가 없습니다.")

        found_keywords = result.keywords

        # 6. 중복 키워드 제거
        new_keywords = []

        existing = {
            keyword.casefold()
            for keyword in keywords
        }

        for keyword in found_keywords:

            keyword = keyword.strip()

            if not keyword:
                continue

            if keyword.casefold() in existing:
                continue

            existing.add(keyword.casefold())
            new_keywords.append(keyword)

            if len(new_keywords) >= 8:
                break

        # 7. 키워드 파일에 저장
        if new_keywords:

            with open(
                KEYWORD_FILE,
                "a",
                encoding="utf-8"
            ) as file:

                for keyword in new_keywords:
                    file.write(f"{today}|{keyword}\n")

        # 8. 화면에 키워드 표시
        for keyword in new_keywords:

            keywords.append(keyword)
            keyword_list.insert(tk.END, keyword)

        # 9. 완료 안내
        messagebox.showinfo(
            "AI 분석 완료",
            "추출된 핵심 키워드:\n\n"
            + (
                "\n".join(new_keywords)
                if new_keywords
                else "새로 추가할 키워드가 없습니다."
            )
        )

    except Exception as error:

        messagebox.showerror(
            "AI 분석 실패",
            str(error)
        )

    finally:

        extract_button.config(state=tk.NORMAL)

    # 분석 시작
    extract_button.config(
        state=tk.DISABLED,
        text="AI 분석 중..."
    )

    request_date = today

    # AI 요청은 별도 작업에서 실행
    def worker():

        try:

            client = Anthropic(timeout=30.0)

            response = client.messages.parse(
                model="claude-haiku-5-5",
                max_tokens=500,

                messages=[
                    {
                        "role": "user",
                        "content": f"""
너는 초보 개발자의 TIL 학습 도우미야.

다음 학습 내용을 분석해서
가장 중요한 핵심 키워드를 추출해줘.

조건:
1. 핵심 키워드는 3~8개 추천해.
2. Python, Git 등 기술 용어를 우선해.
3. 글에서 직접 언급하지 않았더라도
   학습 내용과 명확하게 관련된 개념은 추천할 수 있어.
4. 관련성이 낮은 키워드는 제외해.
5. 키워드는 한국어 또는 일반적인 기술 명칭으로 작성해.
6. 빈 내용이나 의미 없는 글에서는 키워드를 만들지 마.

학습 내용:
<til>
{content}
</til>
"""
                    }
                ],

                output_format=KeywordResult
            )

            result = response.parsed_output

            if result is None:
                raise ValueError("AI 분석 결과가 비어 있습니다.")

            found_keywords = result.keywords

            root.after(
                0,
                lambda: finish_extraction(
                    found_keywords,
                    request_date
                )
            )

        except Exception as error:

            error_message = str(error)

            root.after(
                0,
                lambda: extraction_error(
                    error_message
                )
            )

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


# =========================
# 추출 결과 저장
# =========================

def finish_extraction(found_keywords, request_date):

    # 날짜가 바뀌었다면 이전 날짜 결과를 저장하지 않음
    check_date()

    if request_date != today:
        extraction_error(
            "날짜가 변경되었습니다. 다시 분석해주세요."
        )
        return

    added_keywords = []

    for keyword in found_keywords:

        keyword = keyword.strip()

        if not keyword:
            continue

        # 대소문자를 구분하지 않고 중복 확인
        if any(
            keyword.casefold() == saved.casefold()
            for saved in keywords
        ):
            continue

        if len(added_keywords) >= 8:
            break

        keywords.append(keyword)

        keyword_list.insert(
            tk.END,
            keyword
        )

        added_keywords.append(keyword)

    if added_keywords:

        with open(
            KEYWORD_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            for keyword in added_keywords:

                file.write(
                    f"{today}|{keyword}\n"
                )

    extract_button.config(
        state=tk.NORMAL,
        text="🤖 AI 키워드 자동 추출"
    )

    if added_keywords:

        messagebox.showinfo(
            "AI 분석 완료",
            f"{len(added_keywords)}개의 키워드를 추가했습니다.\n\n"
            + "\n".join(added_keywords)
        )

    else:

        messagebox.showinfo(
            "AI 분석 완료",
            "새롭게 추가할 키워드가 없습니다."
        )


# =========================
# AI 분석 오류 처리
# =========================

def extraction_error(error_message):

    extract_button.config(
        state=tk.NORMAL,
        text="🤖 AI 키워드 자동 추출"
    )

    messagebox.showerror(
        "AI 분석 오류",
        f"키워드를 추출하지 못했습니다.\n\n"
        f"{error_message}"
    )

# TIL 저장 버튼

# =========================
# AI 키워드 추출 버튼
# =========================

extract_button = tk.Button(
    root,
    text="🤖 AI 키워드 자동 추출",
    command=extract_ai_keywords,
    width=25,
    bg="#4F46E5",
    fg="white",
    font=("Arial", 11, "bold")
)

extract_button.pack(pady=10)

# =========================
# AI 분석 오류 처리
# =========================

def extraction_error(error_message):

    extract_button.config(
        state=tk.NORMAL,
        text="🤖 AI 키워드 자동 추출"
    )

    messagebox.showerror(
        "AI 분석 오류",
        f"키워드를 추출하지 못했습니다.\n\n"
        f"{error_message}"
    )

def clear_all_keywords():

    check_date()

    if not keywords:
        messagebox.showinfo(
            "알림",
            "삭제할 키워드가 없습니다."
        )
        return

    confirm = messagebox.askyesno(
        "전체 삭제",
        "오늘의 모든 키워드를 삭제하시겠습니까?"
    )

    if not confirm:
        return

    try:
        if KEYWORD_FILE.exists():

            lines = KEYWORD_FILE.read_text(
                encoding="utf-8"
            ).splitlines()

            remaining = [
                line for line in lines
                if not line.startswith(f"{today}|")
            ]

            KEYWORD_FILE.write_text(
                "\n".join(remaining)
                + ("\n" if remaining else ""),
                encoding="utf-8"
            )

    except OSError as error:
        messagebox.showerror(
            "삭제 오류",
            str(error)
        )
        return

    keywords.clear()
    keyword_list.delete(0, tk.END)

    messagebox.showinfo(
        "완료",
        "오늘의 키워드를 모두 삭제했습니다."
    )

import os
from anthropic import Anthropic
from pydantic import BaseModel

# Claude가 반환할 결과 형식
class KeywordResult(BaseModel):
    keywords: list[str]


# Claude AI 키워드 추출
def extract_ai_keywords():

    check_date()

    # 작성창에서 공부한 내용 가져오기
    content = result_text.get("1.0", tk.END).strip()

    if not content:
        messagebox.showwarning(
            "알림",
            "먼저 TIL 내용을 작성해주세요."
        )
        return

    # API 키 확인
    if not os.getenv("ANTHROPIC_API_KEY"):
        messagebox.showerror(
            "연결 오류",
            "Claude API 키가 설정되지 않았습니다."
        )
        return

    extract_button.config(
        state=tk.DISABLED,
        text="Claude 분석 중..."
    )

    try:
        client = Anthropic(timeout=30.0)

        response = client.messages.parse(
            model="claude-haiku-5-5",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "다음 TIL 내용을 분석해 핵심 학습 키워드를 "
                        "3~8개 추출해줘. 중복은 제외하고 "
                        "실제로 공부한 내용을 중심으로 정리해.\n\n"
                        + content
                    )
                }
            ],
            output_format=KeywordResult
        )

        if response.parsed_output is None:
            raise ValueError("Claude의 분석 결과가 비어 있습니다.")

        found_keywords = response.parsed_output.keywords

        existing = {word.casefold() for word in keywords}
        added = []

        for word in found_keywords:
            word = word.strip()

            if not word or word.casefold() in existing:
                continue

            existing.add(word.casefold())
            added.append(word)

            if len(added) == 8:
                break

        # 파일에 먼저 저장
        if added:
            with open(KEYWORD_FILE, "a", encoding="utf-8") as file:
                for word in added:
                    file.write(f"{today}|{word}\n")

        # 화면에 표시
        for word in added:
            keywords.append(word)
            keyword_list.insert(tk.END, word)

        messagebox.showinfo(
            "Claude 분석 완료",
            "추가된 키워드:\n\n"
            + ("\n".join(added) if added else "새 키워드 없음")
        )

    except Exception as error:
        messagebox.showerror(
            "Claude 연결 오류",
            str(error)
        )

    finally:
        extract_button.config(
            state=tk.NORMAL,
            text="🤖 Claude AI 키워드 추출"
        )

        