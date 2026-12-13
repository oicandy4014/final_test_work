import math
import re
from collections import Counter

_STOPWORDS = set("""
경우 부분 내용 사용 개념 설명 방식 결과 비교 방법 예시 정의 원리 특징 주의
그리고 그러나 또한 따라서 예를 이를 이런 이러한 해당 각각 가장 매우 여러 통해
대한 위해 보다 하는 한다 했다 된다 있는 없는 있다 없다 이다 아니다 같은
the and for with from this that these those are was were into can how what
""".split())

_TOKEN = re.compile(r"[A-Za-z가-힣][A-Za-z0-9가-힣]*")
_HEADING = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(.+)$", re.MULTILINE)
_PARTICLE = re.compile(r"(?:에서는|에서도|으로는|으로도|으로|에서|에게|까지|부터|은|는|을|를|의|에)$")


def _normalize(token: str) -> str:
    token = token.lower()
    match = _PARTICLE.search(token)
    if match and match.start() >= 2 and re.search(r"[가-힣]", token[:match.start()]):
        return token[:match.start()]
    return token


def extract_keywords(text: str, top_k: int = 8) -> list[str]:
    """본문에서 핵심 용어를 최대 top_k개 반환한다."""
    if top_k <= 0 or not text.strip():
        return []

    vocabulary = {_normalize(token) for token in _TOKEN.findall(text)}

    def candidates(source: str):
        for token in _TOKEN.findall(source):
            term = _normalize(token)
            if len(term) >= 3 and term[-1] in "이가와과도" and term[:-1] in vocabulary:
                term = term[:-1]
            if 2 <= len(term) <= 24 and term not in _STOPWORDS:
                yield term

    paragraphs = re.split(r"\n[ \t]*\n", text.strip())
    heading_terms = set(candidates("\n".join(_HEADING.findall(text))))
    frequency = Counter()
    paragraph_frequency = Counter()

    for paragraph in paragraphs:
        terms = Counter(candidates(paragraph))
        frequency.update(terms)
        paragraph_frequency.update(terms.keys())

    def rank(term: str):
        idf = 1 + math.log((1 + len(paragraphs)) / (1 + paragraph_frequency[term]))
        heading_bonus = 5 if term in heading_terms else 0
        return (-(frequency[term] * idf + heading_bonus), term)

    return sorted(frequency, key=rank)[:top_k]
