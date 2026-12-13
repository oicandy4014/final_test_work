from pathlib import Path
from typing import Any

def format_markdown(
    summary: str,
    keywords: list[str],
    quizzes: list[dict[str, Any]],
    title: str = "Study Note Quiz Result",
) -> str:

    lines = []

    # 제목
    lines.append(f"# {title}")
    lines.append("")

    # 요약
    lines.append("## 1. Summary")
    lines.append("")
    lines.append(summary if summary else "요약 결과가 없습니다.")
    lines.append("")

    # 키워드
    lines.append("## 2. Keywords")
    lines.append("")

    if keywords:
        for index, keyword in enumerate(keywords, start=1):
            lines.append(f"{index}. {keyword}")
    else:
        lines.append("추출된 키워드가 없습니다.")

    lines.append("")

    # 퀴즈
    lines.append("## 3. Quiz")
    lines.append("")

    if quizzes:
        for index, quiz in enumerate(quizzes, start=1):
            lines.append(f"### Q{index}")
            lines.append("")
            lines.append(quiz.get("question", ""))
            lines.append("")
    else:
        lines.append("생성된 퀴즈가 없습니다.")

    # 정답
    lines.append("## 4. Answers")
    lines.append("")

    if quizzes:
        for index, quiz in enumerate(quizzes, start=1):
            lines.append(f"{index}. {quiz.get('answer', '')}")
    else:
        lines.append("정답이 없습니다.")

    lines.append("")

    return "\n".join(lines)


def save_markdown(
    summary: str,
    keywords: list[str],
    quizzes: list[dict[str, Any]],
    output_path: str = "outputs/sample_result.md",
    title: str = "Study Note Quiz Result",
) -> str:

    content = format_markdown(
        summary=summary,
        keywords=keywords,
        quizzes=quizzes,
        title=title,
    )

    path = Path(output_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        content,
        encoding="utf-8",
    )

    return str(path)
    