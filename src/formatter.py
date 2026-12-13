from pathlib import Path
from typing import Any


def format_markdown(
    summary: str,
    keywords: list[str],
    quizzes: list[dict[str, Any]],
    title: str = "Study Note Quiz Result",
) -> str:
    """
    요약, 키워드, 퀴즈 결과를 Markdown 문자열로 변환한다.

    Args:
        summary: 요약된 텍스트
        keywords: 핵심 키워드 목록
        quizzes: 생성된 퀴즈 목록
        title: 문서 제목

    Returns:
        Markdown 형식의 문자열
    """

    lines = []
