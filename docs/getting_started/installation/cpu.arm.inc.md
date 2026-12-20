<!-- markdownlint-disable MD041 -->
--8<-- [start:installation]

vLLM은 Arm CPU에서 기본적인 모델 추론과 서빙을 지원합니다. NEON 명령어와 FP32, FP16, BF16 자료형을 사용할 수 있습니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- 운영체제는 Linux입니다.
- 컴파일러는 `gcc/g++ >= 12.3.0`을 권장합니다(선택 사항).
- 명령어 집합 아키텍처(ISA)가 NEON을 지원해야 합니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

vLLM 0.11.2부터 Arm용으로 미리 빌드한 wheel을 제공합니다. 이 wheel에는 미리 컴파일한 C++ 바이너리가 포함돼 있습니다.

```bash
# For a specific release, replace `latest` with `tags/v<version>`.
export VLLM_WHEEL=$(curl -s https://api.github.com/repos/vllm-project/vllm/releases/latest | \
    jq -r '.assets[] | select(.name | contains("+cpu-") and endswith("_aarch64.whl")) | .browser_download_url')
uv pip install "${VLLM_WHEEL}" --torch-backend cpu
```

??? console "pip"
    ```bash
    pip install "${VLLM_WHEEL}" --extra-index-url https://download.pytorch.org/whl/cpu
    ```

`uv`를 사용하는 방법은 vLLM `v0.6.6` 이상에서 동작합니다. `uv`는 `--extra-index-url`로 지정한 인덱스에 [기본 인덱스보다 높은 우선순위를 부여합니다](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes). 예를 들어 최신 공개 릴리스가 `v0.6.6.post1`이어도 `--extra-index-url`을 지정해 그보다 앞선 커밋을 설치할 수 있습니다. `pip`는 두 인덱스의 패키지를 합쳐 가장 최신 버전만 선택하므로 릴리스 이전의 개발 버전을 설치하기 어렵습니다.

#### 최신 코드 설치하기 {#install-the-latest-code_1}

LLM 추론 기술은 빠르게 발전합니다. 최신 코드에는 아직 출시되지 않은 버그 수정, 성능 개선, 새 기능이 포함될 수 있습니다. 다음 릴리스 전에 최신 코드를 시험할 수 있도록 vLLM은 `v0.11.2`부터 커밋마다 Arm CPU용 wheel을 빌드해 <https://wheels.vllm.ai/nightly>에 게시합니다. CPU 전용 wheel에는 다음 인덱스를 사용하세요.

- `https://wheels.vllm.ai/nightly/cpu/vllm`

다음 명령으로 나이틀리 인덱스에서 설치합니다.

```bash
uv pip install vllm --extra-index-url https://wheels.vllm.ai/nightly/cpu --index-strategy first-index --torch-backend cpu
```

??? console "pip 사용 시 주의 사항"

    나이틀리 인덱스에서 `pip`로 설치하는 방식은 _지원하지 않습니다_. `pip`는 `--extra-index-url`과 기본 인덱스의 패키지를 합쳐 최신 버전만 선택하므로 릴리스 이전의 개발 버전을 설치하기 어렵습니다. `uv`는 [추가 인덱스를 기본 인덱스보다 우선합니다](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes).

    `pip`를 꼭 사용해야 한다면 https://wheels.vllm.ai/nightly/cpu/vllm 에서 wheel 파일의 전체 URL을 복사해 직접 지정하세요.

    ```bash
    pip install https://wheels.vllm.ai/2f3f441f84bd5b35ec8aa9fcfffb540f107da8a7/vllm-0.23.1rc1.dev901%2Bg2f3f441f8.cpu-cp38-abi3-manylinux_2_34_aarch64.whl --extra-index-url https://download.pytorch.org/whl/cpu # current nightly build (the filename will change!)
    ```

#### 특정 커밋 설치하기 {#install-specific-revisions_1}

동작이 바뀌거나 성능이 저하된 시점을 이진 탐색으로 찾는 등 이전 커밋의 wheel이 필요하다면 URL에 커밋 해시를 지정하세요.

```bash
export VLLM_COMMIT=730bd35378bf2a5b56b6d3a45be28b3092d26519 # use full commit hash from the main branch
uv pip install vllm --extra-index-url https://wheels.vllm.ai/${VLLM_COMMIT}/cpu --index-strategy first-index --torch-backend cpu
```

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

먼저 권장 컴파일러를 설치하세요. 빌드 중 발생할 수 있는 문제를 피하려면 `gcc/g++ >= 12.3.0`을 기본 컴파일러로 사용하세요. 다음은 Ubuntu 22.04에서 실행하는 예입니다.

```bash
sudo apt-get update  -y
sudo apt-get install -y --no-install-recommends ccache git curl wget ca-certificates gcc-12 g++-12 libtcmalloc-minimal4 libnuma-dev ffmpeg libsm6 libxext6 libgl1 jq lsof
sudo update-alternatives --install /usr/bin/gcc gcc /usr/bin/gcc-12 10 --slave /usr/bin/g++ g++ /usr/bin/g++-12
```

다음으로 vLLM 저장소를 복제하세요.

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

마지막으로 vLLM을 빌드하고 설치하세요.

```bash
VLLM_TARGET_DEVICE=cpu uv pip install . --no-build-isolation
```

vLLM을 개발하려면 편집 가능 모드로 설치하세요.

```bash
VLLM_TARGET_DEVICE=cpu uv pip install -e . --no-build-isolation
```

AWS Graviton3 인스턴스에서 호환성을 테스트했습니다.

!!! warning "`LD_PRELOAD` 설정"
    wheel로 설치한 CPU용 vLLM을 사용하기 전에 TCMalloc을 설치하고 `LD_PRELOAD`에 추가하세요.
    ```bash
    # install TCMalloc
    sudo apt-get install -y --no-install-recommends libtcmalloc-minimal4

    # manually find the path
    sudo find / -iname *libtcmalloc_minimal.so.4
    TC_PATH=...

    # add them to LD_PRELOAD
    export LD_PRELOAD="$TC_PATH:$LD_PRELOAD"
    ```

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

Docker Hub에서 최신 이미지를 내려받으려면 다음 명령을 실행하세요.

```bash
docker pull vllm/vllm-openai-cpu:latest-arm64
```

특정 vLLM 버전의 이미지를 내려받을 수도 있습니다.

```bash
export VLLM_VERSION=$(curl -s https://api.github.com/repos/vllm-project/vllm/releases/latest | jq -r .tag_name | sed 's/^v//')
docker pull vllm/vllm-openai-cpu:v${VLLM_VERSION}-arm64
```

사용 가능한 이미지 태그는 [Docker Hub의 태그 목록](https://hub.docker.com/r/vllm/vllm-openai-cpu/tags)에서 확인하세요.

다음과 같이 이미지를 실행합니다.

```bash
docker run \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    -p 8000:8000 \
    --env "HF_TOKEN=<secret>" \
    vllm/vllm-openai-cpu:latest-arm64 <args...>
```

Docker 이미지로 최신 코드도 사용해 볼 수 있습니다. 이 이미지는 CI와 테스트 전용이며 운영 환경용으로 제공하지 않습니다. 며칠 후 만료됩니다.

최신 코드에는 버그가 있거나 동작이 불안정할 수 있으므로 주의하세요.

```bash
export VLLM_COMMIT=6299628d326f429eba78736acb44e76749b281f5 # use full commit hash from the main branch
docker pull public.ecr.aws/q9t5s3a7/vllm-ci-postmerge-repo:${VLLM_COMMIT}-arm64-cpu
```

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

#### 대상 ARM CPU에 맞춰 빌드하기 {#building-for-your-target-arm-cpu}

```bash
docker build -f docker/Dockerfile.cpu \
        --platform=linux/arm64 \
        --build-arg VLLM_CPU_ARM_BF16=<false (default)|true> \
        --tag vllm-cpu-env \
        --target vllm-openai .
```

!!! note "기본값은 자동 감지입니다"
    기본적으로 빌드 시스템의 CPU 플래그를 읽어 BF16, NEON 등 ARM CPU 명령어 집합을 자동 감지합니다. 교차 컴파일할 때는 `VLLM_CPU_ARM_BF16` 빌드 인수를 사용하세요.

    - `VLLM_CPU_ARM_BF16=true`로 설정하면 빌드 시스템의 지원 여부와 관계없이 ARM BF16 지원을 활성화합니다.
    - `VLLM_CPU_ARM_BF16=false`로 설정하면 자동 감지합니다(기본값).

##### 예제 {#examples}

###### ARM에서 자동 감지로 직접 빌드하기 {#auto-detection-build-native-arm}

```bash
# Building on ARM64 system - platform auto-detected
docker build -f docker/Dockerfile.cpu \
        --tag vllm-cpu-arm64 \
        --target vllm-openai .
```

###### BF16을 지원하는 ARM용으로 교차 컴파일하기 {#cross-compile-for-arm-with-bf16-support}

```bash
# Building on ARM64 for newer ARM CPUs with BF16
docker build -f docker/Dockerfile.cpu \
        --build-arg VLLM_CPU_ARM_BF16=true \
        --tag vllm-cpu-arm64-bf16 \
        --target vllm-openai .
```

###### x86_64에서 BF16을 지원하는 ARM64용으로 교차 컴파일하기 {#cross-compile-from-x86_64-to-arm64-with-bf16}

```bash
# Requires Docker buildx with ARM emulation (QEMU)
docker buildx build -f docker/Dockerfile.cpu \
        --platform=linux/arm64 \
        --build-arg VLLM_CPU_ARM_BF16=true \
        --build-arg max_jobs=4 \
        --tag vllm-cpu-arm64-bf16 \
        --target vllm-openai \
        --load .
```

!!! note "ARM BF16 요구 사항"
    ARM BF16을 사용하려면 ARMv8.6-A 이상(FEAT_BF16)이 필요합니다. AWS Graviton3/4, AmpereOne 등 최신 ARM 프로세서에서 지원합니다.

#### OpenAI 서버 시작하기 {#launching-the-openai-server_1}

```bash
docker run --rm \
            --security-opt seccomp=unconfined \
            --cap-add SYS_NICE \
            --shm-size=4g \
            -p 8000:8000 \
            -e VLLM_CPU_KVCACHE_SPACE=<KV cache space> \
            -e VLLM_CPU_OMP_THREADS_BIND=<CPU cores for inference> \
            vllm-cpu-arm64 \
            meta-llama/Llama-3.2-1B-Instruct \
            --dtype=bfloat16 \
            other vLLM OpenAI server arguments
```

!!! tip "--privileged를 대체하는 옵션"
    `--privileged=true`보다 권한을 좁히려면 `--cap-add SYS_NICE --security-opt seccomp=unconfined`를 사용하세요.

--8<-- [end:build-image-from-source]
--8<-- [start:extra-information]
--8<-- [end:extra-information]

<!-- upstream-blob: f414933beb49a45329e1c4847af6ce73b53698e8 -->
