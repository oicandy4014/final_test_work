from __future__ import annotations

import re
from typing import Any


def _split_sentences(text: str) -> list[str]:
    """본문을 문장 단위로 분리하고 앞뒤 공백을 정리합니다."""
    if not text or not text.strip():
        return []

    # 줄바꿈을 공백으로 통일한 뒤 마침표/물음표/느낌표/한국어 종결 뒤 기준으로 분리
    normalized = re.sub(r"\s+", " ", text.strip())
    raw_sentences = re.split(r"(?<=[.!?다요음함임])\s+", normalized)

    sentences: list[str] = []
    for s in raw_sentences:
        cleaned = s.strip(" \t\r\n-*•")
        if len(cleaned) >= 15:
            sentences.append(cleaned)
    return sentences


def _mask_keyword_in_sentence(sentence: str, keyword: str) -> str | None:
    """문장 내 키워드를 빈칸으로 치환합니다. 찾지 못하면 None을 반환합니다."""
    if not keyword or not keyword.strip():
        return None

    kw = keyword.strip()
    # 대소문자 구분 없이 정확히 일치하는 키워드 위치 탐색 (단어 경계 우선)
    pattern = re.compile(rf"(?<!\w){re.escape(kw)}(?!\w)", flags=re.IGNORECASE)
    match = pattern.search(sentence)

    if not match:
        # 한글 조사 등이 붙은 경우를 대비한 부분 일치 폴백
        fallback_pattern = re.compile(re.escape(kw), flags=re.IGNORECASE)
        match = fallback_pattern.search(sentence)

    if not match:
        return None

    start, end = match.span()
    blank = " (      ) "
    masked = f"{sentence[:start].rstrip()}{blank}{sentence[end:].lstrip()}"
    return re.sub(r"\s{2,}", " ", masked).strip()


def generate_quizzes(
    text: str,
    keywords: list[str],
    num_questions: int = 5,
    use_hf_fill_mask: bool = False,
    hf_model_name: str = "klue/roberta-base",
) -> list[dict[str, Any]]:
    """
    본문과 키워드 리스트를 바탕으로 복습용 퀴즈(빈칸 채우기형)를 생성합니다.

    Args:
        text: 강의노트 또는 문서 본문
        keywords: 핵심 키워드 리스트
        num_questions: 생성할 최대 문항 수
        use_hf_fill_mask: True일 경우 Hugging Face fill-mask 파이프라인 보조 활용
        hf_model_name: fill-mask에 사용할 Hugging Face 모델명

    Returns:
        [
            {
                "type": "blank",
                "question": "...",
                "answer": "...",
                "source_keyword": "..."
            },
            ...
        ]
    """
    if num_questions <= 0 or not text or not keywords:
        return []

    sentences = _split_sentences(text)
    if not sentences:
        return []

    quizzes: list[dict[str, Any]] = []
    used_sentences: set[str] = set()
    used_keywords: set[str] = set()

    # 1단계: 키워드가 포함된 문장을 찾아 빈칸 채우기 문제 생성
    for kw in keywords:
        if len(quizzes) >= num_questions:
            break

        kw_clean = kw.strip()
        if not kw_clean or kw_clean.lower() in used_keywords:
            continue

        for sent in sentences:
            if sent in used_sentences:
                continue
            # 너무 긴 문장은 문제 가독성이 떨어지므로 길이 제한
            if len(sent) > 180:
                continue

            question = _mask_keyword_in_sentence(sent, kw_clean)
            if question:
                quizzes.append(
                    {
                        "type": "blank",
                        "question": question,
                        "answer": kw_clean,
                        "source_keyword": kw_clean,
                    }
                )
                used_sentences.add(sent)
                used_keywords.add(kw_clean.lower())
                break

    # 2단계(선택): Hugging Face fill-mask 파이프라인으로 추가 문항 보완
    if use_hf_fill_mask and len(quizzes) < num_questions:
        try:
            from transformers import pipeline

            fill_mask = pipeline("fill-mask", model=hf_model_name)
            mask_token = fill_mask.tokenizer.mask_token or "[MASK]"

            for kw in keywords:
                if len(quizzes) >= num_questions:
                    break
                kw_clean = kw.strip()
                if not kw_clean or kw_clean.lower() in used_keywords:
                    continue

                for sent in sentences:
                    if sent in used_sentences or len(sent) > 160:
                        continue
                    masked_for_model = re.sub(
                        re.escape(kw_clean), mask_token, sent, count=1, flags=re.IGNORECASE
                    )
                    if mask_token in masked_for_model:
                        _ = fill_mask(masked_for_model, top_k=1)
                        display_q = masked_for_model.replace(mask_token, "(      )")
                        quizzes.append(
                            {
                                "type": "blank",
                                "question": display_q,
                                "answer": kw_clean,
                                "source_keyword": kw_clean,
                            }
                        )
                        used_sentences.add(sent)
                        used_keywords.add(kw_clean.lower())
                        break
        except Exception as exc:
            # 모델 로드 실패 시 전체 파이프라인이 죽지 않도록 로그만 남기고 통과
            print(f"[quiz_generator] HF fill-mask fallback skipped: {exc}")

    return quizzes


if __name__ == "__main__":
    sample_text = (
        "과적합은 모델이 학습 데이터에만 지나치게 맞춰져 새로운 데이터에 대한 일반화 성능이 떨어지는 현상이다. "
        "이를 줄이기 위해 드롭아웃이나 데이터 증강, 교차검증 같은 기법을 자주 사용한다. "
        "드롭아웃은 학습 과정에서 일부 뉴런을 무작위로 비활성화하여 특정 경로에 의존하는 것을 막는다. "
        "교차검증은 데이터를 여러 폴드로 나누어 학습과 검증을 반복함으로써 평가의 신뢰도를 높인다."
    )
    sample_keywords = ["과적합", "드롭아웃", "교차검증", "일반화"]

    result = generate_quizzes(sample_text, sample_keywords, num_questions=4)
    for idx, item in enumerate(result, start=1):
        print(f"Q{idx}. {item['question']}")
        print(f"   정답: {item['answer']} (키워드: {item['source_keyword']})\n")