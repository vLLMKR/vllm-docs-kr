---
toc_depth: 3
---

# CPU

vLLM은 여러 종류의 CPU를 지원하는 Python 라이브러리입니다. 사용할 CPU를 선택하면 제조사별 설치 방법을 확인할 수 있습니다.

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:installation"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:installation"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:installation"

=== "IBM Z (S390X)"

    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:installation"

## 기술 논의 {#technical-discussions}

주요 논의는 [vLLM Slack](https://slack.vllm.ai/)의 `#sig-cpu` 채널에서 진행합니다.

CPU 백엔드와 관련된 GitHub 이슈를 등록할 때는 제목에 `[CPU Backend]`를 넣어 주세요. 그러면 `cpu` 레이블이 붙어 관련 이슈를 쉽게 찾을 수 있습니다.

## 요구 사항 {#requirements}

- Python 3.11~3.14가 필요합니다.

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:requirements"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:requirements"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:requirements"

=== "IBM Z (S390X)"

    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:requirements"

## Python으로 설치하기 {#set-up-using-python}

### 새 Python 환경 만들기 {#create-a-new-python-environment}

--8<-- "docs/getting_started/installation/python_env_setup.inc.md"

### 미리 빌드한 wheel 설치하기 {#pre-built-wheels}

인덱스 URL을 지정할 때는 반드시 `cpu` 변형의 하위 디렉터리를 사용하세요.
예를 들어 나이틀리 빌드 인덱스는 `https://wheels.vllm.ai/nightly/cpu/`입니다.

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:pre-built-wheels"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:pre-built-wheels"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:pre-built-wheels"

=== "IBM Z (S390X)"

    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:pre-built-wheels"

### 소스에서 wheel 빌드하기 {#build-wheel-from-source}

#### 컴파일 없이 Python 코드만 빌드하기 {#python-only-build}

이 방법을 사용하려면 해당 플랫폼용으로 [미리 빌드한 wheel](#pre-built-wheels)이 있어야 합니다.

[GPU에서 Python 코드만 빌드하는 방법](./gpu.md#python-only-build)을 따르되, 빌드 명령은 다음과 같이 바꾸세요.

```bash
VLLM_USE_PRECOMPILED=1 VLLM_PRECOMPILED_WHEEL_VARIANT=cpu VLLM_TARGET_DEVICE=cpu uv pip install --editable .
```

#### 컴파일을 포함한 전체 빌드 {#full-build}

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:build-wheel-from-source"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:build-wheel-from-source"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:build-wheel-from-source"

=== "IBM Z (s390x)"

    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:build-wheel-from-source"

## Docker로 설치하기 {#set-up-using-docker}

### 미리 빌드한 이미지 사용하기 {#pre-built-images}

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:pre-built-images"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:pre-built-images"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:pre-built-images"

=== "IBM Z (S390X)"

    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:pre-built-images"

### 소스에서 이미지 빌드하기 {#build-image-from-source}

=== "Intel/AMD x86"

    --8<-- "docs/getting_started/installation/cpu.x86.inc.md:build-image-from-source"

=== "ARM AArch64"

    --8<-- "docs/getting_started/installation/cpu.arm.inc.md:build-image-from-source"

=== "Apple silicon"

    --8<-- "docs/getting_started/installation/cpu.apple.inc.md:build-image-from-source"

=== "IBM Z (S390X)"
    --8<-- "docs/getting_started/installation/cpu.s390x.inc.md:build-image-from-source"

## AMD Zen 최적화 {#amd-zen-optimizations}

--8<-- "docs/getting_started/installation/cpu.x86.inc.md:amd-zen-optimizations"

## 실행 시 사용하는 환경 변수 {#related-runtime-environment-variables}

- `VLLM_CPU_KVCACHE_SPACE`는 KV 캐시 크기를 지정합니다. 예를 들어 `VLLM_CPU_KVCACHE_SPACE=40`은 KV 캐시에 40GiB를 할당합니다. 값이 클수록 vLLM이 더 많은 요청을 병렬로 처리할 수 있습니다. 하드웨어 구성과 메모리 관리 방식에 맞춰 설정하세요. 기본값은 `0`입니다.
- `VLLM_CPU_OMP_THREADS_BIND`는 OpenMP 스레드 전용 CPU 코어를 지정합니다. CPU ID 목록, `auto`(기본값), `nobind` 중에서 선택하세요. 예를 들어 `VLLM_CPU_OMP_THREADS_BIND=0-31`은 OpenMP 스레드 32개를 CPU 코어 0~31에 고정합니다. `VLLM_CPU_OMP_THREADS_BIND=0-31|32-63`은 텐서 병렬화 프로세스 2개를 사용합니다. 랭크 0의 OpenMP 스레드 32개는 코어 0~31에, 랭크 1의 스레드는 코어 32~63에 고정합니다. `auto`를 사용하면 각 랭크의 스레드가 해당 NUMA 노드의 코어에 고정됩니다. `nobind`는 개별 코어에 스레드를 고정하지 않고 사용자가 지정한 OpenMP 변수를 상속합니다. 이때 스레드 수는 표준 환경 변수 `OMP_NUM_THREADS`로 결정됩니다. 스레드 고정이 활성화되고 Intel OpenMP를 미리 불러온 상태라면 vLLM이 워커별로 `KMP_AFFINITY`를 설정하며 기본값으로 `KMP_BLOCKTIME=5`와 `KMP_TPAUSE=0`을 사용합니다. 사용자가 내보낸 `KMP_BLOCKTIME`과 `KMP_TPAUSE` 값은 유지됩니다.
- `VLLM_CPU_NUM_OF_RESERVED_CPU`는 OpenMP 스레드에 할당하지 않고 남겨 둘 CPU 코어의 총수를 지정합니다. `VLLM_CPU_OMP_THREADS_BIND`가 `auto`일 때만 적용됩니다. 기본적으로 x86, ARM, RISC-V에서는 CPU를 총 `local_world_size`개, PowerPC와 S390X에서는 1개 남깁니다. KV 전송을 활성화하면 로컬 랭크마다 CPU를 1개씩 더 남깁니다. 예약한 CPU는 로컬 랭크들에 나누어 할당합니다.
- `CPU_VISIBLE_MEMORY_NODES`는 `CUDA_VISIBLE_DEVICES`와 비슷하게 vLLM CPU 워커가 볼 수 있는 NUMA 메모리 노드를 지정합니다. `VLLM_CPU_OMP_THREADS_BIND`가 `auto`일 때만 적용됩니다. 특정 노드를 숨기거나 노드에 스레드를 고정하는 순서를 바꾸는 등 자동 고정 방식을 세밀하게 제어할 수 있습니다.
- `VLLM_ZENTORCH_WEIGHT_PREPACK`(AMD Zen 전용)은 `ZenCpuPlatform`이 활성화된 경우 모델을 불러올 때 선형 계층의 가중치를 ZenDNN의 블록 형식으로 미리 패킹합니다. 추론할 때마다 형식을 변환할 필요가 없습니다. 기본값은 `1`(활성화)입니다. [AMD Zen 최적화](#amd-zen-optimizations)를 참고하세요.

## 자주 묻는 질문 {#faq}

### 어떤 `dtype`을 사용해야 하나요? {#which-dtype-should-be-used}

- 현재 CPU용 vLLM은 모델의 기본 설정을 `dtype`으로 사용합니다. PyTorch의 CPU용 float16 지원이 불안정하므로 성능이나 정확도에 문제가 생기면 `dtype=bfloat16`을 명시하는 것이 좋습니다.
- AMD Zen CPU(`ZenCpuPlatform`)에서 `float16`을 사용하려면 Venice(6세대 EPYC)부터 제공되는 AVX512-FP16이 필요합니다. Turin(5세대 EPYC)과 이전 세대에서는 `bfloat16`과 `float32`만 지원합니다. `float16`으로 선언한 모델은 불러올 때 자동으로 `bfloat16`으로 변환됩니다. [AMD Zen 최적화](#amd-zen-optimizations)를 참고하세요.

### CPU에서 vLLM 서비스를 시작하려면 어떻게 하나요? {#how-to-launch-a-vllm-service-on-cpu}

- 온라인 서빙에서는 CPU에 너무 많은 스레드가 몰리지 않도록 서빙 프레임워크에 CPU 코어 1~2개를 남겨 두는 것이 좋습니다. 예를 들어 물리 코어가 32개라면 프레임워크용으로 CPU 31을 남겨 두고 추론 스레드에 CPU 0~30을 할당합니다.

```bash
export VLLM_CPU_KVCACHE_SPACE=40
export VLLM_CPU_OMP_THREADS_BIND=0-30
vllm serve facebook/opt-125m --dtype=bfloat16
```

기본 설정인 자동 스레드 고정을 사용해도 됩니다.

```bash
export VLLM_CPU_KVCACHE_SPACE=40
export VLLM_CPU_NUM_OF_RESERVED_CPU=1
vllm serve facebook/opt-125m --dtype=bfloat16
```

`world_size == 1`이면 vLLM 프런트엔드 프로세스에 CPU 1개를 직접 예약하는 것이 좋습니다.

### CPU에서 어떤 모델을 지원하나요? {#what-are-supported-models-on-cpu}

CPU 플랫폼에서 검증한 모델의 최신 전체 목록은 [CPU 지원 모델](../../models/hardware_supported_models/cpu.md)에서 확인하세요.

### 지원하는 CPU 모델의 벤치마크 설정 예제는 어디에 있나요? {#how-to-find-benchmark-configuration-examples-for-supported-cpu-models}

[CPU 지원 모델](../../models/hardware_supported_models/cpu.md)에 있는 각 모델의 최적화된 실행 설정은 vLLM 벤치마크 모음의 CPU 테스트 파일 `serving-tests-cpu.json`에 들어 있습니다. 전체 테스트는 모델 유형별로 텍스트 전용은 `serving-tests-cpu-text.json`, 멀티모달은 `serving-tests-cpu-multimodal.json`, 임베딩은 `serving-tests-cpu-embed.json`에 정의돼 있습니다.
설정을 결정하는 방법은 [성능 벤치마크 세부 정보](../../../.buildkite/performance-benchmarks/README.md#performance-benchmark-details)를 참고하세요.
이 설정으로 지원 모델의 성능을 측정하려면 [vLLM 벤치마크 모음 수동 실행](../../benchmarking/dashboard.md#manually-trigger-the-benchmark) 절차에 따라 CPU 환경에서 실행하세요.

다음은 최적화된 설정으로 CPU에서 지원하는 모든 모델의 성능을 측정하는 명령입니다.

```bash
ON_CPU=1 bash .buildkite/performance-benchmarks/scripts/run-performance-benchmarks.sh
```

벤치마크 결과는 `./benchmark/results/`에 저장됩니다.
이 디렉터리에 생성되는 `.commands` 파일에는 벤치마크용 예제 명령이 모두 들어 있습니다.

`tensor-parallel-size`는 시스템의 NUMA 노드 수에 맞추는 것이 좋습니다. 현재 릴리스에서는 `tensor-parallel-size=6`을 지원하지 않습니다.
다음 명령으로 사용 가능한 NUMA 노드 수를 확인하세요.

```bash
lscpu | grep "NUMA node(s):" | awk '{print $3}'
```

성능을 비교할 때는 [vLLM 성능 대시보드](https://hud.pytorch.org/benchmark/llms?repoName=vllm-project%2Fvllm&deviceName=cpu)도 참고할 수 있습니다.
같은 벤치마크 모음으로 측정한 기본 모델의 CPU 성능 결과를 제공합니다.

#### 명령만 생성하기(Dry-Run) {#dry-run}

벤치마크를 실행하지 않고 최적화된 실행 설정만 확인하려면 Dry-Run 모드를 사용하세요.
`run-performance-benchmarks.sh`를 실행할 때 환경 변수 `DRY_RUN=1`을 지정하면
모든 명령이 `./benchmark/results/`에 생성됩니다.

```bash
ON_CPU=1 DRY_RUN=1 bash .buildkite/performance-benchmarks/scripts/run-performance-benchmarks.sh
```

다른 JSON 파일을 지정하면 임베딩 모델 등 다른 모델의 실행 설정도 확인할 수 있습니다.

```bash
ON_CPU=1 SERVING_JSON=serving-tests-cpu-embed.json DRY_RUN=1 bash .buildkite/performance-benchmarks/scripts/run-performance-benchmarks.sh
```

`MODEL_FILTER`와 `DTYPE_FILTER`를 지정하면 해당 모델 ID와 자료형에 맞는 명령만 생성됩니다.

```bash
ON_CPU=1 SERVING_JSON=serving-tests-cpu-text.json DRY_RUN=1 MODEL_FILTER=meta-llama/Llama-3.1-8B-Instruct DTYPE_FILTER=bfloat16  bash .buildkite/performance-benchmarks/scripts/run-performance-benchmarks.sh
```

### AMD Zen 최적화를 활성화하려면 어떻게 하나요? {#how-do-i-enable-amd-zen-optimizations}

AMD Zen 4 또는 Zen 5 CPU에서는 `zen` 추가 의존성을 지정해 CPU용 wheel을 설치하세요. 그러면 vLLM이 해당 릴리스에서 테스트한 `zentorch` 버전을 설치합니다.

```bash
export VLLM_VERSION=$(curl -s https://api.github.com/repos/vllm-project/vllm/releases/latest | jq -r .tag_name | sed 's/^v//')
uv pip install "vllm[zen]" --extra-index-url https://wheels.vllm.ai/${VLLM_VERSION}/cpu --index-strategy first-index --torch-backend cpu
```

!!! warning "주의"
    vLLM 0.27.0과 0.27.1에서는 `zentorch`를 지원하지 않습니다.

vLLM은 플랫폼을 자동 감지해 선형 계층 연산에 ZenDNN으로 최적화한 커널을 사용합니다. 별도 플래그는 필요 없습니다. 활성화 여부를 확인하려면 서버 시작 로그에서 플랫폼을 선택한 줄을 찾아보세요.

```bash
vllm serve Qwen/Qwen3-0.6B 2>&1 | grep "AMD Zen CPU detected with zentorch installed"
```

백엔드별로 각 선형 계층에 어떤 커널을 할당했는지 확인하려면 `VLLM_LOGGING_LEVEL=DEBUG`로 다시 실행하고 `CPU unquantized GEMM dispatch`를 검색하세요.

감지 조건, 지원 자료형, `VLLM_ZENTORCH_WEIGHT_PREPACK` 설정은 [AMD Zen 최적화](#amd-zen-optimizations)를 참고하세요.

### `VLLM_CPU_OMP_THREADS_BIND`는 어떻게 정하나요? {#how-to-decide-vllm_cpu_omp_threads_bind}

- 대부분의 경우 기본값인 `auto`를 권장합니다. 이상적인 구성에서는 각 OpenMP 스레드를 전용 물리 코어에 고정하고, 같은 랭크의 스레드는 같은 NUMA 노드에 배치합니다. 기본적으로 예약한 CPU는 다른 vLLM 구성 요소가 사용합니다. x86, ARM, RISC-V에서는 총 `local_world_size`개의 CPU를 남기며, KV 전송을 활성화하면 로컬 랭크마다 1개씩 더 남깁니다. 성능 문제가 있거나 스레드가 예상과 다르게 배치된다면 아래 예처럼 직접 고정해 보세요.

- 다음은 하이퍼스레딩을 활성화한 논리 CPU 코어 16개, 물리 CPU 코어 8개인 시스템의 예입니다.

??? console "명령어"

    ```console
    $ lscpu -e # check the mapping between logical CPU cores and physical CPU cores

    # The "CPU" column means the logical CPU core IDs, and the "CORE" column means the physical core IDs. On this platform, two logical cores are sharing one physical core.
    CPU NODE SOCKET CORE L1d:L1i:L2:L3 ONLINE    MAXMHZ   MINMHZ      MHZ
    0    0      0    0 0:0:0:0          yes 2401.0000 800.0000  800.000
    1    0      0    1 1:1:1:0          yes 2401.0000 800.0000  800.000
    2    0      0    2 2:2:2:0          yes 2401.0000 800.0000  800.000
    3    0      0    3 3:3:3:0          yes 2401.0000 800.0000  800.000
    4    0      0    4 4:4:4:0          yes 2401.0000 800.0000  800.000
    5    0      0    5 5:5:5:0          yes 2401.0000 800.0000  800.000
    6    0      0    6 6:6:6:0          yes 2401.0000 800.0000  800.000
    7    0      0    7 7:7:7:0          yes 2401.0000 800.0000  800.000
    8    0      0    0 0:0:0:0          yes 2401.0000 800.0000  800.000
    9    0      0    1 1:1:1:0          yes 2401.0000 800.0000  800.000
    10   0      0    2 2:2:2:0          yes 2401.0000 800.0000  800.000
    11   0      0    3 3:3:3:0          yes 2401.0000 800.0000  800.000
    12   0      0    4 4:4:4:0          yes 2401.0000 800.0000  800.000
    13   0      0    5 5:5:5:0          yes 2401.0000 800.0000  800.000
    14   0      0    6 6:6:6:0          yes 2401.0000 800.0000  800.000
    15   0      0    7 7:7:7:0          yes 2401.0000 800.0000  800.000

    # On this platform, it is recommended to only bind openMP threads on logical CPU cores 0-7 or 8-15
    $ export VLLM_CPU_OMP_THREADS_BIND=0-7
    $ python examples/basic/offline_inference/basic.py
    ```

- NUMA를 사용하는 다중 소켓 시스템에 vLLM CPU 백엔드를 배포하고 텐서 병렬화나 파이프라인 병렬화를 활성화하면 각 NUMA 노드를 하나의 TP/PP 랭크로 취급합니다. 다른 NUMA 노드의 메모리에 접근하지 않도록 같은 랭크의 CPU 코어는 같은 NUMA 노드에서 선택하세요.

### `VLLM_CPU_KVCACHE_SPACE`는 어떻게 정하나요? {#how-to-decide-vllm_cpu_kvcache_space}

기본값 `0`은 이 변수로 KV 캐시 크기를 변경하지 않는다는 뜻입니다. 값을 지정하면 GiB 단위로 적용합니다. 예를 들어 `VLLM_CPU_KVCACHE_SPACE=40`은 40GiB입니다. 공간이 클수록 더 많은 요청을 동시에 처리하고 더 긴 문맥을 사용할 수 있습니다. 다만 각 NUMA 노드의 메모리 용량을 고려해야 합니다. 각 TP 랭크가 사용하는 메모리는 가중치 조각의 크기와 `VLLM_CPU_KVCACHE_SPACE`의 합입니다. 이 값이 NUMA 노드 하나의 용량을 초과하면 메모리가 부족해 TP 워커가 `exitcode 9`로 종료됩니다. 이 변수는 이전 버전과의 호환을 위한 설정이므로 새로 설정할 때는 `--kv-cache-memory-bytes`를 사용하세요.

### CPU용 vLLM의 성능을 조정하려면 어떻게 하나요? {#how-to-do-performance-tuning-for-vllm-cpu}

먼저 스레드 고정과 KV 캐시 공간을 올바르게 설정했고 실제로 적용됐는지 확인하세요. vLLM 벤치마크를 실행하면서 `htop`으로 CPU 코어 사용량을 관찰하면 스레드 고정 상태를 확인할 수 있습니다.

`--block-size`에는 32의 배수를 사용하세요. 기본값은 128입니다.

추론 배치 크기는 성능을 좌우하는 주요 매개변수입니다. 일반적으로 배치가 크면 처리량이 늘고 작으면 지연 시간이 줄어듭니다. 최대 배치 크기를 기본값부터 조정해 처리량과 지연 시간의 균형을 맞추면 해당 플랫폼에서 CPU용 vLLM의 성능을 개선할 수 있습니다. 다음 두 매개변수가 중요합니다.

- `--max-num-batched-tokens`는 한 배치의 최대 토큰 수를 결정하며 첫 토큰 생성 성능에 더 큰 영향을 줍니다. 기본값은 다음과 같습니다.
    - 오프라인 추론은 `4096 * world_size`입니다.
    - 온라인 서빙은 `2048 * world_size`입니다.
- `--max-num-seqs`는 한 배치의 최대 시퀀스 수를 결정하며 출력 토큰 생성 성능에 더 큰 영향을 줍니다.
    - 오프라인 추론은 `256 * world_size`입니다.
    - 온라인 서빙은 `128 * world_size`입니다.

CPU용 vLLM은 여러 CPU 소켓과 메모리 노드를 활용하기 위해 데이터 병렬 처리(DP), 텐서 병렬화(TP), 파이프라인 병렬화(PP)를 지원합니다. 자세한 조정 방법은 [최적화 및 성능 조정](../../configuration/optimization.md)을 참고하세요. CPU 소켓과 메모리 노드가 충분하면 DP, TP, PP를 함께 사용하는 것이 좋습니다.

### CPU용 vLLM은 어떤 양자화 구성을 지원하나요? {#which-quantization-configs-does-vllm-cpu-support}

- CPU용 vLLM은 다음 양자화 방식을 지원합니다.
    - AWQ (x86, s390x, Power)
    - GPTQ (x86, s390x, Power)
    - compressed-tensor INT8 W8A8(x86과 s390x 전용)

### Docker에서 실행할 때 왜 `get_mempolicy: Operation not permitted`가 표시되나요? {#why-do-i-see-get_mempolicy-operation-not-permitted-when-running-in-docker}

Docker 등 일부 컨테이너 환경에서는 런타임의 기본 seccomp 설정이나 권한 설정에 따라 vLLM이 사용하는 NUMA 관련 시스템 호출(`get_mempolicy`, `migrate_pages` 등)을 차단합니다. 이때 `get_mempolicy: Operation not permitted` 같은 경고가 표시될 수 있습니다. 기능은 정상적으로 동작하지만 NUMA 메모리 고정과 이동 최적화가 적용되지 않아 성능이 떨어질 수 있습니다.

Docker에서 이 최적화를 사용하려면 다음 옵션을 참고하세요. `seccomp=unconfined`는 컨테이너의 seccomp 필터를 해제하므로, 권한을 최소화하려면 예제 주석처럼 기본 프로필에서 필요한 시스템 호출만 허용하세요.

```bash
docker run ... --cap-add SYS_NICE --security-opt seccomp=unconfined  ...

# 1) `--cap-add SYS_NICE` is to address `get_mempolicy` EPERM issue.

# 2) `--security-opt seccomp=unconfined` is to enable `migrate_pages` for `numa_migrate_pages()`.
# Actually, `seccomp=unconfined` bypasses the seccomp for container,
# if it's unacceptable, you can customize your own seccomp profile,
# based on docker/runtime default.json and add `migrate_pages` to `SCMP_ACT_ALLOW` list.

# reference : https://docs.docker.com/engine/security/seccomp/
```

`--privileged=true`로 실행하는 방법도 있지만 더 많은 권한을 부여하므로 일반적으로 권장하지 않습니다.

Kubernetes에서는 워크로드 YAML에 다음 설정을 추가해 같은 효과를 얻을 수 있습니다.

```yaml
securityContext:
  seccompProfile:
    type: Unconfined
  capabilities:
    add:
    - SYS_NICE
```

<!-- upstream-blob: 8bf727b3c77151128e1e3f4c22469df59fb46b35 -->
