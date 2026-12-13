\# 퀴즈 생성 프로젝트 (`final\_test\_work`)



`sample\_data/lecture\_note.md` 같은 학습 자료를 바탕으로 핵심 내용을 요약·추출하고, 퀴즈 생성 모듈을 통해 학습용 문제를 구성하는 Python 프로젝트입니다.



\## 폴더 및 파일 구조



```text

final\_test\_work/

├── main.py                  # 전체 파이프라인 실행 진입점

├── requirements.txt         # 의존성 패키지 목록

├── README.md                # 프로젝트 안내 문서

├── sample\_data/

│   └── lecture\_note.md      # 샘플 강의 노트 입력 파일

├── src/

│   ├── \_\_init\_\_.py

│   ├── loader.py            # 입력 데이터 로더

│   ├── summarizer.py        # 본문 요약 모듈

│   ├── keyword\_extractor.py # 핵심 키워드 추출 모듈

│   ├── quiz\_generator.py    # 퀴즈 생성 모듈

│   └── formatter.py         # 출력 포맷 모듈

└── outputs/

&#x20;   └── sample\_result.md     # 퀴즈 생성 실행 결과 샘플

