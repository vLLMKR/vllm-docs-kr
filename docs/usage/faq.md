# 자주 묻는 질문 {#frequently-asked-questions}

<!-- upstream-blob: 2c8680cb6f7b59c4ff201a22cf51fc949118e4da -->

> **Q.** OpenAI API를 사용해 하나의 포트에서 여러 모델을 서빙하려면 어떻게 해야 하나요?

**A.** 현재 vLLM의 OpenAI 호환 서버 인스턴스 하나로는 여러 모델을 동시에 서빙할 수 없습니다.
대신 모델별로 서버 인스턴스를 하나씩 실행할 수 있습니다. 이때 별도의 라우팅 계층을 두고 각 요청을 해당 모델을 담당하는 서버로 전달하면 됩니다.

---

> **Q.** 오프라인 추론으로 임베딩을 생성하려면 어떤 모델을 사용하면 되나요?

**A.** [e5-mistral-7b-instruct](https://huggingface.co/intfloat/e5-mistral-7b-instruct) 또는 [BAAI/bge-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5)를 사용해 보세요.
다른 모델은 [지원 모델 목록](../models/supported_models.md)에서 확인할 수 있습니다.

vLLM은 은닉 상태(hidden state)를 추출해 [Llama-3-8B](https://huggingface.co/meta-llama/Meta-Llama-3-8B)나 [Mistral-7B-Instruct-v0.3](https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3) 같은 텍스트 생성 모델을 임베딩 모델로 자동 변환할 수 있습니다.
다만 이렇게 변환한 모델은 임베딩 작업에 특화해 학습한 모델보다 성능이 낮을 것으로 예상됩니다.

---

> **Q.** vLLM에 같은 프롬프트를 입력해도 실행할 때마다 결과가 달라질 수 있나요?

**A.** 네. vLLM은 실행할 때마다 출력 토큰의 로그 확률(logprobs)이 같다고 보장하지 않습니다.
PyTorch 연산의 수치적 불안정성 때문에 로그 확률이 달라질 수 있습니다. 배치 구성이 바뀌면 PyTorch의 배치 연산 결과가 매번 동일하지 않을 수 있어 로그 확률에도 차이가 생길 수 있습니다.
자세한 내용은 PyTorch 문서의 [수치 정확도](https://pytorch.org/docs/stable/notes/numerical_accuracy.html#batched-computations-or-slice-computations) 섹션을 참고하세요.

vLLM에서는 같은 요청이라도 동시에 처리하는 다른 요청이나 배치 크기에 따라 배치 구성이 달라질 수 있습니다.
추측 디코딩(speculative decoding) 과정에서 배치를 확장할 때도 마찬가지입니다.
이러한 배치 구성의 차이와 PyTorch 연산의 수치적 불안정성이 맞물리면 토큰을 생성하는 각 단계에서 로짓(logit)과 로그 확률이 조금씩 달라질 수 있습니다.
이 차이가 누적되면 다른 토큰이 샘플링될 수 있습니다. 한 번 다른 토큰이 선택되면 이후 생성 결과는 더 크게 달라질 가능성이 높습니다.

## 생성 결과의 편차를 줄이는 방법 {#mitigation-strategies}

- 연산의 안정성을 높이고 결과의 편차를 줄이려면 `float32`를 사용하세요. 다만 메모리가 더 많이 필요합니다.
- `bfloat16`을 사용 중이라면 `float16`으로 바꾸는 것도 도움이 될 수 있습니다.
- 샘플링 온도(temperature)가 0보다 클 때는 요청별로 시드를 지정하면 더 일관된 결과를 얻는 데 도움이 됩니다. 다만 연산 정밀도에 따른 차이는 여전히 생길 수 있습니다.
