import argparse
from pathlib import Path

from src.loader import load_text
from src.summarizer import summarize
from src.keyword_extractor import extract_keywords
from src.quiz_generator import generate_quizzes
from src.formatter import save_markdown

def unique_path(path: str) -> str:
    """파일이 이미 있으면 _1, _2 ... 를 붙여 덮어쓰지 않는 경로를 반환한다."""
    p = Path(path)
    if not p.exists():
        return str(p)
    n = 1
    while True:
        candidate = p.with_name(f"{p.stem}_{n}{p.suffix}")
        if not candidate.exists():
            return str(candidate)
        n += 1

def main():
    """
    Study Note Quiz Generator의 전체 실행 과정 관리
    """

    # CLI 인자 설정
    parser = argparse.ArgumentParser(
        description="강의 노트를 요약하고 복습 퀴즈를 생성합니다."
    )

    parser.add_argument(
        "input",
        help="입력 파일 경로 (.txt, .md, .pdf)"
    )

    parser.add_argument(
    "-o", "--output",
    default=None,
    help="결과 Markdown 파일 경로 (기본: outputs/result.md, 있으면 번호 추가)"
    )

    parser.add_argument(
        "-k", "--keywords",
        type=int,
        default=8,
        help="추출할 핵심 키워드 개수"
    )

    parser.add_argument(
        "-q", "--questions",
        type=int,
        default=5,
        help="생성할 퀴즈 개수"
    )

    parser.add_argument(
        "--skip-summary",
        action="store_true",
        help="요약 모델 실행 생략"
    )

    args = parser.parse_args()

    if args.keywords <= 0 or args.questions <= 0:
        parser.error("키워드와 퀴즈 개수는 1 이상이어야 합니다.")

    # 1. 파일 읽기
    print("[1/5] 강의 노트 불러오는 중...")

    text = load_text(args.input)

    print(f"텍스트 로딩 완료: {len(text)}자")

    # 2. 텍스트 요약
    print("[2/5] 텍스트 요약 중...")

    if args.skip_summary:
        summary = "요약 기능을 건너뛰었습니다."
    else:
        summary = summarize(text)

    print("요약 완료")

    # 3. 키워드 추출
    print("[3/5] 핵심 키워드 추출 중...")

    keywords = extract_keywords(
        text,
        top_k=args.keywords
    )

    print(f"추출된 키워드: {keywords}")

    # 4. 퀴즈 생성
    print("[4/5] 복습 퀴즈 생성 중...")

    quizzes = generate_quizzes(
        text,
        keywords,
        num_questions=args.questions
    )

    print(f"생성된 퀴즈: {len(quizzes)}개")

    # 5. Markdown 저장
    print("[5/5] 결과 저장 중...")

    title = f"{Path(args.input).stem} - Study Note Quiz"

    output_path = save_markdown(
        summary=summary,
        keywords=keywords,
        quizzes=quizzes,
        output_path=args.output or unique_path("outputs/result.md"),
        title=title
    )

    print(f"\n작업 완료! 결과 파일: {output_path}")


if __name__ == "__main__":
    main()
