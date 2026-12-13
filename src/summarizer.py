import torch
from transformers import pipeline

from src.loader import chunk_text


MODEL_NAME = "eenzeenee/t5-base-korean-summarization"


def summarize(
    text: str,
    max_length: int = 150,
    min_length: int = 30,
    model_name: str = MODEL_NAME,
) -> str:
    """
    Hugging Face 모델을 이용하여 입력 텍스트를 요약한다.

    Args:
        text: 요약할 원본 텍스트
        max_length: 최대 출력 토큰 수
        min_length: 최소 출력 토큰 수
        model_name: Hugging Face 모델 이름

    Returns:
        요약된 텍스트
    """

    if not text or not text.strip():
        return ""

    if min_length <= 0 or max_length <= min_length:
        raise ValueError("0 < min_length < max_length 조건이 필요합니다.")

    # GPU 사용 가능 여부 확인
    device = 0 if torch.cuda.is_available() else -1

    # Hugging Face 요약 파이프라인 생성
    summarizer = pipeline(
        task="summarization",
        model=model_name,
        device=device,
    )

    # 긴 텍스트 분할
    chunks = chunk_text(
        text,
        max_chars=800,
        overlap=100,
    )

    summaries = []

    for chunk in chunks:
        # 짧은 청크는 모델에 입력하지 않음
        if len(chunk.strip()) < 30:
            summaries.append(chunk.strip())
            continue

        # 입력 길이에 따라 요약 길이 조절
        input_tokens = len(
            summarizer.tokenizer.encode(
                chunk,
                truncation=True,
            )
        )

        chunk_max = min(max_length, max(20, input_tokens))
        chunk_min = min(min_length, max(1, chunk_max // 2))

        result = summarizer(
            chunk,
            max_length=chunk_max,
            min_length=chunk_min,
            do_sample=False,
            truncation=True,
        )

        summary = result[0]["summary_text"]

        summaries.append(summary.strip())

    # 청크별 요약 결과 통합
    combined_summary = "\n\n".join(summaries)

    return combined_summary


if __name__ == "__main__":

    sample_text = """
    인공지능은 인간의 지능을 모방하는 컴퓨터 기술이다.
    머신러닝은 인공지능의 한 분야로 데이터에서 패턴을 학습한다.
    딥러닝은 인공신경망을 기반으로 복잡한 데이터의 특징을 학습한다.
    이러한 기술은 이미지 인식, 자연어 처리, 음성 인식 등에 활용된다.
    """

    result = summarize(sample_text)

    print("=== 요약 결과 ===")
    print(result)
