from __future__ import annotations

from functools import lru_cache

import torch
from huggingface_hub import hf_hub_download
from transformers import AutoModelForSeq2SeqLM, PreTrainedTokenizerFast

from src.loader import chunk_text


MODEL_NAME = "eenzeenee/t5-base-korean-summarization"
PREFIX = "summarize: "      # 이 모델은 접두어가 필요하다
MAX_INPUT_TOKENS = 512      # T5 입력 한도


@lru_cache(maxsize=2)
def _load_model(model_name: str):
    """모델과 토크나이저를 한 번만 로드해 재사용한다."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # 이 모델의 tokenizer.json은 pko-t5(BPE, vocab=dict) 형식이라
    # v5의 T5Tokenizer(Unigram 기대)로 로드하면 TypeError가 난다.
    # 따라서 tokenizer.json을 범용 Fast 토크나이저로 직접 로드한다.
    tokenizer_file = hf_hub_download(model_name, "tokenizer.json")
    tokenizer = PreTrainedTokenizerFast(
        tokenizer_file=tokenizer_file,
        eos_token="</s>",
        pad_token="<pad>",
        unk_token="<pad>",
    )
    # v5는 dtype 기본값이 "auto"라 fp16/bf16 체크포인트가 CPU에서 그대로 로드되어 실패할 수 있다
    dtype = torch.float16 if device == "cuda" else torch.float32
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name, dtype=dtype)
    model.to(device)
    model.eval()
    return tokenizer, model, device


def _summarize_chunk(
    chunk: str,
    tokenizer,
    model,
    device: str,
    max_length: int,
    min_length: int,
) -> str:
    encoded = tokenizer(
        PREFIX + chunk,
        return_tensors="pt",
        max_length=MAX_INPUT_TOKENS,
        truncation=True,
    )

    # token_type_ids 등 generate()가 받지 않는 키를 제거한다
    input_ids = encoded["input_ids"].to(device)
    attention_mask = encoded["attention_mask"].to(device)
    input_len = input_ids.shape[1]

    # 요약이 원문 복사가 되지 않도록 출력 상한을 입력의 절반 이하로 제한
    out_max = max(16, min(max_length, input_len // 2))
    out_min = max(5, min(min_length, out_max // 2))

    with torch.no_grad():
        output_ids = model.generate(
            input_ids=input_ids,
            attention_mask=attention_mask,
            max_new_tokens=out_max,
            min_new_tokens=out_min,
            num_beams=4,
            do_sample=False,
            no_repeat_ngram_size=3,
            early_stopping=True,
        )

    return tokenizer.decode(output_ids[0], skip_special_tokens=True).strip()


def summarize(
    text: str,
    max_length: int = 150,
    min_length: int = 30,
    model_name: str = MODEL_NAME,
) -> str:
    """텍스트를 청크 단위로 요약해 하나의 문자열로 반환한다.

    Args:
        text: 요약할 원문
        max_length: 청크당 최대 출력 토큰 수
        min_length: 청크당 최소 출력 토큰 수
        model_name: Hugging Face 모델 이름
    """
    if not text or not text.strip():
        return ""

    if min_length <= 0 or max_length <= min_length:
        raise ValueError("0 < min_length < max_length 조건이 필요합니다.")

    tokenizer, model, device = _load_model(model_name)

    # 한글은 800자가 512토큰을 넘을 수 있어 뒤가 잘리므로 청크를 더 작게 나눈다
    chunks = chunk_text(text, max_chars=500, overlap=50)

    summaries: list[str] = []
    errors: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        chunk = chunk.strip()
        if not chunk:
            continue

        # 너무 짧은 청크는 요약하지 않고 그대로 사용
        if len(chunk) < 60:
            summaries.append(chunk)
            continue

        try:
            summary = _summarize_chunk(
                chunk, tokenizer, model, device, max_length, min_length
            )
        except Exception as exc:
            msg = f"청크 {index}/{len(chunks)}: {type(exc).__name__}: {exc}"
            print(f"[summarizer] 요약 실패 - {msg}")
            errors.append(msg)
            continue

        if summary:
            summaries.append(summary)

    # 전부 실패했는데 조용히 빈 결과를 돌려주지 않는다
    if not summaries and errors:
        raise RuntimeError("모든 청크 요약에 실패했습니다.\n" + "\n".join(errors[:3]))

    return "\n\n".join(summaries)


if __name__ == "__main__":
    sample_text = """
    인공지능은 인간의 지능을 모방하는 컴퓨터 기술이다.
    머신러닝은 인공지능의 한 분야로 데이터에서 패턴을 학습한다.
    딥러닝은 인공신경망을 기반으로 복잡한 데이터의 특징을 학습한다.
    이러한 기술은 이미지 인식, 자연어 처리, 음성 인식 등에 활용된다.
    """

    print("=== 요약 결과 ===")
    print(summarize(sample_text))
