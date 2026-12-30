# vLLM V1 {#vllm-v1}

<!-- upstream-blob: 0046332d2137786d9c1b819ac0167106382587bd -->

!!! announcement "공지"

    V0 엔진 전체가 사용 중단 예정입니다. 자세한 내용은 [RFC #18571](https://github.com/vllm-project/vllm/issues/18571)을 참고하세요.

    V0 엔진에서는 정상적으로 동작하지만 V1에서는 동작하지 않는 사례가 있다면 [GitHub](https://github.com/vllm-project/vllm) 또는 [vLLM Slack](https://inviter.co/vllm-slack)에 알려 주세요.

vLLM V0는 다양한 모델과 하드웨어를 지원했지만, 각 기능을 따로 개발하다 보니 시스템 구조가 갈수록 복잡해졌습니다.
그 결과 기존 시스템에 새 기능을 통합하기가 어려워졌고, 기술 부채도 쌓였습니다.
이런 문제를 해결하려면 시스템을 더 단순하고 일관된 구조로 다시 설계해야 했습니다.

vLLM V1은 V0에서 안정성이 검증된 모델, GPU 커널, 유틸리티 등을 그대로 사용합니다.
스케줄러, KV 캐시 관리자, 워커, 샘플러, API 서버 등 핵심 구성 요소는 대폭 재설계했습니다.
덕분에 각 구성 요소가 일관된 방식으로 동작하고, 시스템을 유지보수하거나 새로운 기능을 추가하기가 더 쉬워졌습니다.

V1의 구체적인 목표는 다음과 같습니다.

- **코드 구조를 단순화하고 모듈별로 나누어** 쉽게 수정할 수 있게 합니다.
- CPU 오버헤드를 거의 없애 **높은 성능**을 확보합니다.
- **주요 최적화 기법을 하나의 아키텍처에 통합**합니다.
- 기능과 최적화 옵션을 기본으로 활성화해 **별도 설정이 필요 없도록** 합니다.

핵심 엔진을 V1으로 업그레이드한 결과, 특히 긴 컨텍스트를 처리할 때 성능이 크게 향상되었습니다.
성능 벤치마크 결과는 추후 추가할 예정입니다.

자세한 내용은 2025년 1월 27일에 게시된 vLLM 블로그 글 [vLLM V1의 핵심 아키텍처 개편](https://blog.vllm.ai/2025/01/27/v1-alpha-release.html)을 참고하세요.

이 가이드에서는 vLLM V1의 **주요 변경 사항과 알려진 제약 사항**을 설명합니다.
vLLM 팀은 V1을 기본 엔진으로 사용하기 위한 작업을 진행해 왔습니다. V1에서 지원하는 기능이 늘어남에 따라 이 가이드도 계속 업데이트합니다.

## V0와 달라진 점 {#differences-from-v0}

V0와 V1의 주요 동작 차이는 다음과 같습니다.

### 청크 단위 프리필(chunked prefill) {#chunked-prefill}

모델이 첫 번째 출력 토큰을 생성하기 전에 입력 프롬프트를 처리하는 단계를 프리필(prefill)이라고 합니다.
청크 단위 프리필을 사용하면 긴 프롬프트를 여러 조각으로 나누어 처리할 수 있습니다.
V0에서는 모델의 특성에 따라 이 기능을 활성화했습니다. V1에서는 사용 가능한 경우 기본적으로 이 기능이 켜져 있습니다.

### CUDA 그래프(CUDA Graphs) {#cuda-graphs}

V1에서 CUDA 그래프를 캡처할 때는 V0보다 메모리가 더 많이 필요합니다.

### 로그 확률(logprobs)의 의미가 달라진 점 {#semantic-changes-to-logprobs}

#### 로그 확률 계산 {#logprobs-calculation}

모델이 다음 토큰 후보마다 매기는 점수를 로짓(logit)이라고 합니다. 이 점수를 확률로 변환한 뒤 로그를 취한 값이 로그 확률입니다.
기본 설정에서 V1은 로짓에 어떤 후처리도 적용하기 전에 모델의 원래 출력으로 로그 확률을 계산해 바로 반환합니다.
이후 샘플링 온도(temperature)에 따라 로짓을 조정하거나 페널티를 적용하면 각 토큰이 선택될 확률이 바뀔 수 있습니다.
따라서 기본 설정에서 반환되는 로그 확률은 다음 토큰을 선택할 때 쓰는 최종 확률을 반영하지 않습니다.

`--logprobs-mode` 옵션으로 반환할 값의 종류와 후처리 적용 여부를 선택할 수 있습니다.
로그 확률을 받으려면 `raw_logprobs`(기본값) 또는 `processed_logprobs`를, 로짓을 받으려면 `raw_logits` 또는 `processed_logits`를 선택하세요.
이름이 raw로 시작하는 모드는 금지어 처리 등 로짓에 대한 후처리를 적용하기 전의 값을 반환합니다.
이름이 processed로 시작하는 모드는 샘플링 온도 조정과 top_k/top_p 필터링을 포함한 모든 후처리를 마친 값을 반환합니다.

#### 프리픽스 캐싱(prefix caching)과 프롬프트 로그 확률 {#prompt-logprobs-with-prefix-caching}

V1에서는 프리픽스 캐싱을 활성화한 상태에서도 프롬프트에 포함된 각 토큰의 로그 확률을 요청할 수 있습니다.
다만 로그 확률 자체는 더 이상 캐시에 저장하지 않습니다.
프롬프트 토큰의 로그 확률을 요청하면 엔진은 해당 요청을 처리할 때 프리픽스 캐시(prefix cache)에서 기존 계산 결과를 읽지 않습니다.
이미 처리한 앞부분까지 포함해 프롬프트 전체의 프리필을 다시 수행하고 로그 확률을 계산합니다.

## 지원 현황 {#feature-support}

vLLM V1의 지원 상태는 다음 세 가지로 구분합니다.

- **🟢 지원** — 모든 기능이 정상적으로 동작하며, 최적화 수준은 V0와 같거나 더 높습니다.
- **🟡 진행 중** — V1에서 지원할 예정이며, 관련 풀 리퀘스트(PR)나 제안서(RFC)가 검토 중입니다.
- **🔴 제거됨** — V1에서 제거한 기능입니다. 수요가 많을 때만 다시 도입할지 검토합니다.

!!! note "참고"
    vLLM V1의 통합 스케줄러는 프롬프트 토큰과 출력 토큰을 같은 방식으로 처리합니다.
    스케줄러가 한 번에 처리할 수 있는 전체 토큰 수에는 한도가 있습니다. 스케줄러는 이 한도 안에서 요청별로 처리할 토큰 수를 매번 조정합니다.
    예를 들어 `{request_id: num_tokens}`와 같은 딕셔너리에 요청 ID별로 배정한 토큰 수를 기록합니다.
    이렇게 하면 프리필 단계와 출력 토큰을 생성하는 디코딩(decoding) 단계를 엄격히 구분하지 않고도 청크 단위 프리필, 프리픽스 캐싱, 추측 디코딩(speculative decoding) 등을 지원할 수 있습니다.

V1 스케줄러는 선입선출(First-Come, First-Served, FCFS) 방식과 우선순위 기반 방식 등 여러 스케줄링 정책을 지원합니다.
선입선출 방식에서는 요청이 들어온 순서대로 처리합니다. 우선순위 기반 방식은 우선순위가 높은 요청부터 처리하고, 우선순위가 같으면 먼저 들어온 요청을 먼저 처리합니다.
`--scheduling-policy` 인수로 사용할 정책을 선택할 수 있습니다.

### 하드웨어 {#hardware}

| 하드웨어      | 지원 상태       |
| ------------- | --------------- |
| **NVIDIA**    | <nobr>🟢</nobr> |
| **AMD**       | <nobr>🟢</nobr> |
| **INTEL GPU** | <nobr>🟢</nobr> |
| **TPU**       | <nobr>🟢</nobr> |
| **CPU**       | <nobr>🟢</nobr> |

!!! note "참고"

    다음과 같은 플러그인을 통해 다른 하드웨어 플랫폼도 지원할 수 있습니다.

    - [vllm-ascend](https://github.com/vllm-project/vllm-ascend)
    - [vllm-spyre](https://github.com/vllm-project/vllm-spyre)
    - [vllm-gaudi](https://github.com/vllm-project/vllm-gaudi)
    - [vllm-openvino](https://github.com/vllm-project/vllm-openvino)

    자세한 내용은 각 플러그인의 저장소를 참고하세요.

### 모델 {#models}

| 모델 유형 | 지원 상태 |
| --------- | --------- |
| **디코더 전용 모델** | <nobr>🟢</nobr> |
| **인코더-디코더 모델** | <nobr>🟢 (Whisper), 🔴 (그 외 모델의 기본 지원)</nobr> |
| **풀링 모델(pooling model)** | <nobr>🟢</nobr> |
| **Mamba 모델** | <nobr>🟢</nobr> |
| **멀티모달 모델** | <nobr>🟢</nobr> |

V1에서 아직 지원하지 않거나 추가 기능을 지원할 예정인 모델의 자세한 현황은 아래에서 확인할 수 있습니다.

#### 풀링 모델 {#pooling-models}

V1은 이제 풀링 모델을 완전히 지원합니다.
마지막 토큰 풀링(last pooling)은 입력의 마지막 토큰에 해당하는 은닉 상태(hidden state)를 선택하는 방식입니다.
이 방식을 사용하는 모델에서도 이제 프리픽스 캐싱과 청크 단위 프리필을 사용할 수 있습니다.

다른 유형의 풀링 모델에서도 프리픽스 캐싱과 청크 단위 프리필을 사용할 수 있도록 작업하고 있습니다.

#### Mamba 모델 {#mamba-models}

일반적인 트랜스포머 어텐션(attention) 대신 선택적 상태 공간 메커니즘(selective state-space mechanism)을 사용하는 모델을 지원합니다.
예를 들어 `Mamba2ForCausalLM`처럼 Mamba-2 레이어를 사용하는 모델을 지원합니다.

Mamba-2 레이어와 일반 어텐션 레이어를 함께 사용하는 하이브리드 모델도 지원합니다.
예를 들어 `Zamba2ForCausalLM`, `NemotronHForCausalLM`, `FalconH1ForCausalLM`, `GraniteMoeHybridForCausalLM` 등이 여기에 해당합니다.

`Lfm2ForCausalLM`처럼 Mamba와 다른 방식을 사용하는 하이브리드 모델도 지원합니다.

이 가이드에서는 위 모델 중 어느 것도 아직 프리픽스 캐싱을 지원하지 않는다고 설명합니다.

#### 인코더-디코더 모델 {#encoder-decoder-models}

Whisper는 V1에서 기본으로 지원합니다. 그 외의 인코더-디코더 모델은 다음과 같이 플러그인을 통해 지원합니다.

- **BART** — 공식 [bart-plugin](https://github.com/vllm-project/bart-plugin)으로 `BartForConditionalGeneration`을 사용할 수 있습니다.
- **Florence-2** — 공식 [bart-plugin](https://github.com/vllm-project/bart-plugin)으로 `Florence2ForConditionalGeneration`을 사용할 수 있습니다.
- **Nemotron 3.5 ASR** — [vllm-nemotron-asr-plugin](https://github.com/Sohaib-Ahmed21/vllm-nemotron-asr-plugin)으로 `Nemotron3_5AsrForRNNT`를 사용할 수 있습니다.
- **Parakeet TDT** — [vllm-parakeet-plugin](https://github.com/Alex-Wengg/vllm-parakeet-plugin)으로 `ParakeetForTDT`를 사용할 수 있습니다.

`MllamaForConditionalGeneration` 같은 다른 인코더-디코더 모델을 지원하려면 위 사례처럼 [플러그인 시스템](../design/plugin_system.md)을 활용해 구현하는 것이 좋습니다.

### 기능 {#features}

| 기능 | 지원 상태 |
| ---- | --------- |
| **프리픽스 캐싱** | <nobr>🟢 지원</nobr> |
| **청크 단위 프리필** | <nobr>🟢 지원</nobr> |
| **LoRA** | <nobr>🟢 지원</nobr> |
| **로그 확률 계산** | <nobr>🟢 지원</nobr> |
| **FP8 KV 캐시** | <nobr>🟢 지원</nobr> |
| **추측 디코딩** | <nobr>🟢 지원</nobr> |
| **프리픽스 캐싱을 사용할 때의 프롬프트 로그 확률** | <nobr>🟢 지원</nobr> |
| **구조화된 출력(structured output)을 위한 대체 백엔드** | <nobr>🟢 지원</nobr> |
| **여러 요청의 프리필을 일부씩 동시에 처리** | <nobr>🟡 [진행 중](https://github.com/vllm-project/vllm/issues/14003)</nobr> |
| **best_of** | <nobr>🔴 [제거됨](https://github.com/vllm-project/vllm/issues/13361)</nobr> |
| **요청별 로짓 프로세서(logits processor)** | <nobr>🔴 [제거됨](https://github.com/vllm-project/vllm/pull/13360)</nobr> |
| **GPU와 CPU 간 KV 캐시 스와핑(swapping)** | <nobr>🔴 제거됨</nobr> |
| **요청별로 구조화된 출력 백엔드 지정** | <nobr>🔴 제거됨</nobr> |

!!! note "참고"

    vLLM V1의 통합 스케줄러는 프롬프트 토큰과 출력 토큰을 같은 방식으로 처리합니다.
    스케줄러가 한 번에 처리할 수 있는 전체 토큰 수에는 한도가 있습니다. 스케줄러는 이 한도 안에서 요청별로 처리할 토큰 수를 매번 조정합니다.
    예를 들어 `{request_id: num_tokens}`와 같은 딕셔너리에 요청 ID별로 배정한 토큰 수를 기록합니다.
    따라서 프리필과 디코딩 단계를 엄격히 구분하지 않고도 청크 단위 프리필, 프리픽스 캐싱, 추측 디코딩 등을 지원할 수 있습니다.

#### 제거된 기능 {#removed-features}

vLLM V1에서는 아키텍처를 대폭 개편하면서 다음과 같은 기존 기능을 제거했습니다.

##### 샘플링 기능 {#sampling-features}

- **best_of** — 사용 빈도가 낮아 제거했습니다. 자세한 내용은 [RFC #13361](https://github.com/vllm-project/vllm/issues/13361)을 참고하세요.
- **요청별 로짓 프로세서** — V0에서는 요청마다 로짓을 조정하는 사용자 정의 함수를 직접 전달할 수 있었습니다. V1에서는 이 기능을 제거했습니다.
  대신 엔진을 시작할 때 **전역 로짓 프로세서**를 등록할 수 있습니다. 자세한 내용은 [RFC #17799](https://github.com/vllm-project/vllm/issues/17799)를 참고하세요.

##### KV 캐시 기능 {#kv-cache-features}

- **GPU와 CPU 간 KV 캐시 스와핑** — 처리 중인 요청을 잠시 중단하고 다른 요청을 먼저 처리하는 것을 선점(preemption)이라고 합니다.
  V1에서는 핵심 아키텍처가 단순해져 선점이 발생해도 GPU와 CPU 사이에서 KV 캐시를 옮길 필요가 없습니다.

##### 구조화된 출력 기능 {#structured-output-features}

- **요청별로 구조화된 출력 백엔드 지정** — 요청마다 구조화된 출력을 생성할 백엔드를 지정하는 기능은 제거했습니다.
  이제 outlines, guidance 등의 대체 백엔드를 지원하며, 특정 백엔드를 사용할 수 없을 때 다른 백엔드로 전환하는 폴백(fallback)도 지원합니다.
