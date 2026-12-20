<!-- markdownlint-disable MD041 MD051 -->
--8<-- [start:installation]

vLLM은 x86 CPU에서 기본적인 모델 추론과 서빙을 지원합니다. FP32, FP16, BF16 자료형을 사용할 수 있습니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- 운영체제는 Linux입니다.
- CPU 플래그는 `avx512f`를 권장합니다. `avx2`에서는 일부 기능만 지원합니다.

!!! tip "팁"
    `lscpu`로 CPU 플래그를 확인하세요.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

vLLM 0.17.0부터 AVX512 또는 AVX2를 지원하는 x86용 wheel을 제공합니다. 다음 명령으로 릴리스 wheel을 설치하세요.

```bash
# For a specific release, replace `latest` with `tags/v<version>`.
export VLLM_WHEEL=$(curl -s https://api.github.com/repos/vllm-project/vllm/releases/latest | \
    jq -r '.assets[] | select(.name | contains("+cpu-") and endswith("_x86_64.whl")) | .browser_download_url')

# use uv
uv pip install "${VLLM_WHEEL}" --torch-backend cpu
```

??? console "pip"
    ```bash
    # use pip
    pip install "${VLLM_WHEEL}" --extra-index-url https://download.pytorch.org/whl/cpu
    ```
!!! warning "`LD_PRELOAD` 설정"
    wheel로 설치한 CPU용 vLLM을 사용하기 전에 Intel OpenMP를 `LD_PRELOAD`에 추가하세요.
    ```bash
    # manually find the path
    sudo find / -iname *libiomp5.so
    IOMP_PATH=...

    # add it to LD_PRELOAD
    export LD_PRELOAD="$IOMP_PATH:$LD_PRELOAD"
    ```

#### 최신 코드 설치하기 {#install-the-latest-code}

다음 명령으로 main 브랜치의 최신 코드에서 빌드한 wheel을 설치합니다.

```bash
uv pip install vllm --extra-index-url https://wheels.vllm.ai/nightly/cpu --index-strategy first-index --torch-backend cpu
```

#### 특정 커밋 설치하기 {#install-specific-revisions}

동작이 바뀌거나 성능이 저하된 시점을 이진 탐색으로 찾는 등 이전 커밋의 wheel이 필요하다면 URL에 커밋 해시를 지정하세요.

```bash
export VLLM_COMMIT=730bd35378bf2a5b56b6d3a45be28b3092d26519 # use full commit hash from the main branch
uv pip install vllm --extra-index-url https://wheels.vllm.ai/${VLLM_COMMIT}/cpu --index-strategy first-index --torch-backend cpu
```

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

먼저 권장 컴파일러를 설치하세요. 빌드 중 발생할 수 있는 문제를 피하려면 `gcc/g++ >= 12.3.0`을 기본 컴파일러로 사용하세요. 다음은 Ubuntu 22.04에서 실행하는 예입니다.

```bash
sudo apt-get update -y
sudo apt-get install -y gcc-12 g++-12 libnuma-dev
sudo update-alternatives --install /usr/bin/gcc gcc /usr/bin/gcc-12 10 --slave /usr/bin/g++ g++ /usr/bin/g++-12
```

--8<-- "docs/getting_started/installation/python_env_setup.inc.md"

vLLM 저장소를 복제하세요.

```bash
git clone https://github.com/vllm-project/vllm.git vllm_source
cd vllm_source
```

필요한 의존성을 설치하세요.

```bash
uv pip install -r requirements/build/cpu.txt --torch-backend cpu --index-strategy unsafe-best-match
uv pip install -r requirements/cpu.txt --torch-backend cpu --index-strategy unsafe-best-match
```

??? console "pip"
    ```bash
    pip install --upgrade pip
    pip install -v -r requirements/build/cpu.txt --extra-index-url https://download.pytorch.org/whl/cpu
    pip install -v -r requirements/cpu.txt --extra-index-url https://download.pytorch.org/whl/cpu
    ```

vLLM을 빌드하고 설치하세요.

```bash
VLLM_TARGET_DEVICE=cpu uv pip install . --no-build-isolation
```

vLLM을 개발하려면 편집 가능 모드로 설치하세요.

```bash
VLLM_TARGET_DEVICE=cpu python3 setup.py develop
```

다른 환경에도 설치할 수 있는 이식 가능한 wheel을 빌드할 수도 있습니다.

```bash
VLLM_TARGET_DEVICE=cpu uv build --wheel --no-build-isolation
```

```bash
uv pip install dist/*.whl
```

??? console "pip"
    ```bash
    VLLM_TARGET_DEVICE=cpu python -m build --wheel --no-isolation
    ```

    ```bash
    pip install dist/*.whl
    ```

!!! warning "`LD_PRELOAD` 설정"
    wheel로 설치한 CPU용 vLLM을 사용하기 전에 TCMalloc과 Intel OpenMP를 설치하고 `LD_PRELOAD`에 추가하세요.
    ```bash
    # install TCMalloc, Intel OpenMP is installed with vLLM CPU
    sudo apt-get install -y --no-install-recommends libtcmalloc-minimal4

    # manually find the path
    sudo find / -iname *libtcmalloc_minimal.so.4
    sudo find / -iname *libiomp5.so
    TC_PATH=...
    IOMP_PATH=...

    # add them to LD_PRELOAD
    export LD_PRELOAD="$TC_PATH:$IOMP_PATH:$LD_PRELOAD"
    ```

!!! example "문제 해결"
    - **NumPy 2.0 이상에서 오류가 발생하면** `pip install "numpy<2.0"`으로 버전을 낮추세요.
    - **CMake가 CUDA를 감지하면** `CMAKE_DISABLE_FIND_PACKAGE_CUDA=ON`을 추가하세요. CUDA가 설치돼 있어도 CPU용 빌드에서는 탐지하지 않습니다.
    - `AMD` CPU에서 [AVX512](https://www.phoronix.com/review/amd-zen4-avx512)를 사용해 vLLM을 실행하려면 4세대(Zen 4/Genoa) 이상 프로세서가 필요합니다.
    - `Could not find a version that satisfies the requirement torch==X.Y.Z+cpu+cpu`와 같은 오류가 발생하면 pip가 의존성을 해결할 수 있도록 [pyproject.toml](https://github.com/vllm-project/vllm/blob/main/pyproject.toml) 수정을 검토하세요.
    ```toml title="pyproject.toml"
    [build-system]
    requires = [
      "cmake>=3.26.1",
      ...
      "torch==X.Y.Z+cpu"   # <-------
    ]
    ```

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

Docker Hub에서 최신 CPU 이미지를 내려받으려면 다음 명령을 실행하세요.

```bash
docker pull vllm/vllm-openai-cpu:latest-x86_64
```

특정 vLLM 버전의 이미지를 내려받을 수도 있습니다.

```bash
export VLLM_VERSION=$(curl -s https://api.github.com/repos/vllm-project/vllm/releases/latest | jq -r .tag_name | sed 's/^v//')
docker pull vllm/vllm-openai-cpu:v${VLLM_VERSION}-x86_64
```

사용 가능한 이미지 태그는 [Docker Hub의 태그 목록](https://hub.docker.com/r/vllm/vllm-openai-cpu/tags)에서 확인하세요.

다음과 같이 이미지를 실행합니다.

```bash
docker run \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    -p 8000:8000 \
    --env "HF_TOKEN=<secret>" \
    vllm/vllm-openai-cpu:latest-x86_64 <args...>
```

### vLLM Recipes로 서빙하기 {#serve-with-vllm-recipes}

CPU 이미지에는 [vLLM Recipes](https://recipes.vllm.ai/) 배포 도구가 포함돼 있습니다.
레시피를 이용해 서빙하면 실행 시점에 사이트를 조회하므로
선택한 모델과 하드웨어에 맞는 최신 공개 레시피를 사용할 수 있습니다.

`--hardware`에 지정할 값은 vLLM Recipes에서 모델을 선택한 후
**Hardware** 메뉴에서 대상 하드웨어를 선택해 확인하세요.
선택한 페이지의 URL에도 하드웨어 키가 들어 있습니다. 예를 들어 `?hardware=xeon6`이면
`--hardware xeon6`을 지정합니다.

일반적인 서빙에는 이미지의 기본 진입점을 유지하세요. 레시피를 사용하려면
진입점을 `serve_with_recipe.sh`로 바꾸세요.

```bash
docker run --rm \
    --shm-size=4g \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    -p 8000:8000 \
    --env "HF_TOKEN=<secret>" \
    --entrypoint tools/recipes/serve_with_recipe.sh \
    vllm/vllm-openai-cpu:latest-x86_64 \
    --model meta-llama/Llama-3.1-8B-Instruct \
    --hardware xeon6
```

Xeon 6에서는 스크립트가 자동으로 하드웨어 감지를 활성화하고
`config.yml`과 `env.sh`를 생성한 뒤 `vllm serve`를 시작합니다.
이미지의 작업 디렉터리는 `/vllm-workspace`로 유지되므로
`examples/` 아래에 있는 레시피 파일의 상대 경로도 그대로 사용할 수 있습니다.

[Recipes 도구 문서](https://github.com/vllm-project/vllm/blob/main/tools/recipes/README.md)에서
대화형 검색 방법과 추가 옵션을 확인하세요.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

#### 대상 CPU에 맞춰 빌드하기 {#building-for-your-target-cpu}

```bash
docker build -f docker/Dockerfile.cpu \
        --build-arg VLLM_CPU_X86=<false (default)|true> \ # For cross-compilation
        --tag vllm-cpu-env \
        --target vllm-openai .
```

#### AMD Zen 최적화를 적용해 빌드하기 {#building-with-amd-zen-optimizations}

AMD Zen 4 또는 Zen 5 호스트(`linux/amd64` 전용)에서는 `vllm-openai-zen` 대상을 사용하세요. 기본 `vllm-openai` 이미지를 확장하고 `vllm[zen]`의 추가 의존성으로 `zentorch`를 설치하므로 실행 시 `ZenCpuPlatform`이 자동으로 활성화됩니다.

```bash
docker build -f docker/Dockerfile.cpu \
        --tag vllm-cpu-zen-env \
        --target vllm-openai-zen .
```

빌드한 이미지는 `vllm-openai`와 같은 인수와 환경 변수를 사용합니다. 아래의 [OpenAI 서버 시작하기](#launching-the-openai-server)를 참고하세요. Zen 최적화를 켜는 데 별도 플래그는 필요 없습니다. 실행 시 동작과 지원 자료형의 제약 사항은 [AMD Zen 최적화](cpu.md#amd-zen-optimizations)에서 확인하세요.

#### OpenAI 서버 시작하기 {#launching-the-openai-server}

```bash
docker run --rm \
            --security-opt seccomp=unconfined \
            --cap-add SYS_NICE \
            --shm-size=4g \
            -p 8000:8000 \
            -e VLLM_CPU_KVCACHE_SPACE=<KV cache space> \
            vllm-cpu-env \
            meta-llama/Llama-3.2-1B-Instruct \
            --dtype=bfloat16 \
            other vLLM OpenAI server arguments
```

--8<-- [end:build-image-from-source]
--8<-- [start:amd-zen-optimizations]

AMD Zen CPU에서 vLLM은 `CpuPlatform`의 하위 클래스인 `ZenCpuPlatform`을 자동으로 선택합니다. 이 플랫폼은 [`zentorch`](https://github.com/amd/ZenDNN-pytorch-plugin)의 ZenDNN 최적화 커널로 선형 계층을 실행합니다. 설치 명령은 자주 묻는 질문의 [AMD Zen 최적화를 활성화하려면 어떻게 하나요?](#how-do-i-enable-amd-zen-optimizations)를 참고하세요.

### 감지 조건 {#detection-rules}

다음 조건을 **모두** 충족하면 `ZenCpuPlatform`을 선택합니다.

- vLLM을 CPU용으로 빌드했습니다.
- `/proc/cpuinfo`에 `AuthenticAMD`와 `avx512`가 표시됩니다.
- `import zentorch`가 성공합니다.

조건을 충족하지 못하면 기본 `CpuPlatform`(oneDNN 또는 sgl-kernel 경로)을 사용합니다.

### 지원 자료형 {#supported-dtypes}

`ZenCpuPlatform.supported_dtypes`에는 항상 `bfloat16`과 `float32`가 포함됩니다. `torch.ops.zentorch.zentorch_is_fp16_supported()`가 AVX512-FP16 지원을 보고하면 `float16`도 추가됩니다. AMD는 Venice(6세대 EPYC)부터 이 기능을 지원합니다. Turin(5세대 EPYC)과 이전 세대에서는 `torch_dtype=float16`으로 선언한 모델을 불러올 때 자동으로 `bfloat16`으로 변환하며, `vllm/config/model.py`에서 `"Your device 'cpu' doesn't support torch.float16. Falling back to torch.bfloat16 for compatibility."` 경고를 출력합니다.

어느 경우든 목록의 첫 항목이 `bfloat16`이므로 `--dtype auto`는 `bfloat16`을 선택합니다.

### MXFP4 체크포인트 {#mxfp4-checkpoints}

`ZenCpuPlatform`에서 zentorch는 별도 플래그 없이 `openai/gpt-oss-20b` 같은 `mxfp4` 체크포인트의 MXFP4 MoE 전문가와 MXFP4 밀집 선형 계층을 서빙합니다. [zentorch 2.14.0.4](https://pypi.org/project/zentorch/2.14.0.4/) 이상이 필요하며, 이전 버전에서는 모델을 불러올 때 이 계층들을 지원 대상으로 인정하지 않습니다.

MoE 실행 경로는 gpt-oss에서 검증했습니다. 다른 로더(compressed-tensors, Quark)로 불러온 MXFP4 MoE 계층도 커널이 해당 구성을 지원하면 같은 전문가를 선택합니다. MXFP4 활성화를 선언한 밀집 계층은 실제로 활성화를 int8로 처리하며, `VLLM_STRICT_QUANT_SCHEME=1`을 설정하면 이 방식을 허용하지 않습니다. 가중치는 확장하거나 다시 양자화하지 않습니다. 체크포인트의 E2M1 코드와 E8M0 스케일은 그대로 ZenDNN에 전달되며 패킹한 복사본에서도 가중치는 4비트로 유지됩니다. 커널은 실행 중 토큰마다 활성화를 int8로 양자화합니다. 동작을 확인하려면 `VLLM_LOGGING_LEVEL=DEBUG`로 시작한 뒤 로그에서 `Using ZEN_CPU Mxfp4 MoE backend` 또는 `Using ZentorchMxFp4LinearKernel for MXFP4 GEMM`을 찾으세요.

### 환경 변수 {#environment-variables}

- `VLLM_ZENTORCH_WEIGHT_PREPACK`(기본값 `1`)을 사용하면 모델을 불러올 때 선형 계층의 가중치를 ZenDNN의 블록 형식으로 미리 패킹합니다. 추론할 때마다 형식을 변환하는 비용을 줄일 수 있습니다. 끄려면 `0`으로 설정하세요.

### Docker {#docker}

`docker/Dockerfile.cpu`의 `vllm-openai-zen` Docker 대상은 기본 `vllm-openai` 이미지에 `vllm[zen]`을 추가합니다. `docker build -f docker/Dockerfile.cpu --target vllm-openai-zen .`으로 빌드하세요. 전체 명령과 실행 방법은 [AMD Zen 최적화를 적용해 빌드하기](#building-with-amd-zen-optimizations)를 참고하세요.

### 참고 자료 {#reference}

설계 배경은 [RFC #35089 — zentorch를 이용한 vLLM 내장 AMD Zen CPU 백엔드](https://github.com/vllm-project/vllm/issues/35089)를 참고하세요.

--8<-- [end:amd-zen-optimizations]
--8<-- [start:extra-information]
--8<-- [end:extra-information]

<!-- upstream-blob: 8e6669cd536915d0f150814857b6adcbf41370e1 -->
