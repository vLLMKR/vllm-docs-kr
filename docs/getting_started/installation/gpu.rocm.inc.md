<!-- markdownlint-disable MD041 MD051 -->
--8<-- [start:installation]

vLLM은 ROCm 6.3 이상에서 AMD GPU를 지원합니다. 현재 ROCm 10.1용 wheel을 제공하며 이전 릴리스의 ROCm 7.2용 wheel도 계속 사용할 수 있습니다.

#### 미리 빌드한 wheel {#prebuilt-wheels}

| ROCm 변형 | Python 버전 | ROCm 버전 | glibc 요구 사항 | 지원 버전 |
| ------------ | -------------- | ------------ | ----------------- | ------------------ |
| `rocm700` | 3.12 | 7.0 | >= 2.35 | `0.14.0`부터 `0.18.0`까지 |
| `rocm721` | 3.12 | 7.2.1 | >= 2.35 | 커밋 `171775f306a333a9cf105bfd533bf3e113d401d9` 이후의 나이틀리 릴리스 |
| `rocm72` | 3.12 | 7.2 | >= 2.39 | 기존 ROCm 7.2 스택 기반의 이전 나이틀리 릴리스(빌드 종료) |
| `rocm101` | 3.14 | 10.1 | >= 2.35 | 나이틀리 릴리스(기본값) |

--8<-- [end:installation]
--8<-- [start:requirements]

- 지원 GPU는 MI200 시리즈(gfx90a), MI300(gfx942), MI350(gfx950), Radeon RX 7900 시리즈(gfx1100/1101), Radeon RX 9000 시리즈(gfx1200/1201), Ryzen AI MAX / AI 300 시리즈(gfx1151/1150)입니다.
- ROCm 6.3 이상이 필요합니다.
    - MI350은 ROCm 7.0 이상이 필요합니다.
    - Ryzen AI MAX / AI 300 시리즈는 ROCm 7.0.2 이상이 필요합니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

vLLM wheel에는 PyTorch와 필요한 모든 의존성이 포함됩니다. 호환성을 위해 함께 제공되는 PyTorch를 사용하세요. 검증된 고성능 실행 환경을 제공하기 위해 여러 ROCm 커널을 컴파일하므로 결과 바이너리가 다른 ROCm 또는 PyTorch 빌드와 호환되지 않을 수 있습니다.
다른 ROCm 버전이나 이미 설치한 PyTorch를 사용하려면 소스에서 vLLM을 빌드해야 합니다. 자세한 내용은 [소스 빌드 안내](#build-wheel-from-source)를 참고하세요.

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

!!! warning "ROCm wheel에는 Python 3.14가 필요합니다"

    현재 미리 빌드한 ROCm wheel은 **Python 3.14**용으로만 제공합니다. Python 3.12나 3.13 등 다른 버전을 사용하면 설치 프로그램이 **아무 경고 없이 PyPI의 CUDA wheel을 대신 설치합니다**. 이 경우 AMD GPU에서 `libcudart.so: cannot open shared object file`과 같은 오류가 발생합니다.

    `python3 --version`으로 Python 버전을 확인하세요.

    Python 3.14가 필요하다면 `uv`로 격리된 환경을 만들 수 있습니다.

    ```bash
    uv venv --python 3.14 --seed --managed-python
    source .venv/bin/activate
    ```

Python 3.14, ROCm 10.1, `glibc >= 2.35` 환경에서는 다음 명령으로 최신 버전의 vLLM을 설치하세요.

```bash
uv pip install vllm --extra-index-url https://wheels.vllm.ai/rocm/ --upgrade
```

!!! tip "팁"
    ROCm 10.1용 wheel은 pip로 ROCm SDK([TheRock](https://github.com/ROCm/TheRock))를 설치합니다. 지원하는 모든 아키텍처의 GPU 커널이 포함됩니다.

    시스템에 설치된 ROCm을 사용하는 기존 ROCm 7.2 스택용 wheel은 이전 릴리스의 `https://wheels.vllm.ai/rocm/${VLLM_VERSION}/rocm72`에서 계속 받을 수 있습니다.

!!! tip "팁"
    최신 vLLM이 지원하는 ROCm 버전은 추가 인덱스 <https://wheels.vllm.ai/rocm/>의 [`vllm` 패키지 목록](https://wheels.vllm.ai/rocm/vllm)에서 확인하세요.

    다음 명령으로 wheel 변형 목록을 자동으로 추출할 수도 있습니다.

    ```bash
    # automatically extract the available rocm variant
    export VLLM_ROCM_VARIANT=$(curl -s https://wheels.vllm.ai/rocm/vllm | grep -oP 'rocm\d+' | head -1)

    # automatically extract the vLLM version
    export VLLM_VERSION=$(curl -s https://wheels.vllm.ai/rocm/vllm | grep -oP 'vllm-\K[0-9.]+' | head -1)

    # inspect if the ROCm version is compatible with your environment
    echo $VLLM_ROCM_VARIANT
    echo $VLLM_VERSION
    ```

특정 vLLM 버전과 ROCm 변형을 지정해 wheel을 설치하려면 다음 명령을 사용하세요.

```bash
# version without the `v`
uv pip install vllm==${VLLM_VERSION} --extra-index-url https://wheels.vllm.ai/rocm/${VLLM_VERSION}/${VLLM_ROCM_VARIANT}

# Example
uv pip install vllm==0.18.0 --extra-index-url https://wheels.vllm.ai/rocm/0.18.0/rocm700
```

!!! warning "`pip` 사용 시 주의 사항"

    vLLM wheel은 `uv`로 설치하는 것이 좋습니다. `pip`는 `--extra-index-url`과 기본 인덱스의 패키지를 합쳐 최신 버전만 선택합니다. 이 때문에 모든 패키지의 버전을 정확히 지정하지 않으면 사용자 지정 인덱스에서 wheel을 설치하기 어렵습니다. `uv`는 [추가 인덱스를 기본 인덱스보다 우선합니다](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes).

    `pip`를 꼭 사용해야 한다면 패키지 이름에 정확한 vLLM 버전을 명시하고 `--extra-index-url`로 사용자 지정 인덱스 URL `https://wheels.vllm.ai/rocm/${VLLM_VERSION}/${VLLM_ROCM_VARIANT}`를 지정하세요.

    ```bash
    pip install vllm==0.18.0+rocm700 --extra-index-url https://wheels.vllm.ai/rocm/0.18.0/rocm700
    ```

#### 최신 코드 설치하기 {#install-the-latest-code_1}

LLM 추론 기술은 빠르게 발전합니다. 최신 코드에는 아직 출시되지 않은 버그 수정, 성능 개선, 새 기능이 포함될 수 있습니다. 다음 릴리스 전에 최신 코드를 시험할 수 있도록 vLLM은 커밋 `171775f306a333a9cf105bfd533bf3e113d401d9`부터 커밋마다 <https://wheels.vllm.ai/rocm/nightly/>에 wheel을 게시합니다. 사용자 지정 인덱스는 `https://wheels.vllm.ai/rocm/nightly/${VLLM_ROCM_VARIANT}`입니다.

**참고**로 나이틀리 wheel을 처음 지원한 ROCm 변형은 ROCm 7.2.1입니다.

최신 나이틀리 인덱스에서 설치하려면 다음 명령을 실행하세요.

```bash
# automatically extract the available rocm variant
export VLLM_ROCM_VARIANT=$(curl -s https://wheels.vllm.ai/rocm/nightly | \
    grep -oP 'rocm\d+' | head -1  | sed 's/%2B/+/g')

# inspect if the ROCm version is compatible with your environment
echo $VLLM_ROCM_VARIANT

uv pip install --pre vllm \
    --extra-index-url https://wheels.vllm.ai/rocm/nightly/${VLLM_ROCM_VARIANT} \
    --index-strategy unsafe-best-match
```

##### 특정 커밋 설치하기 {#install-specific-revisions_1}

동작이 바뀌거나 성능이 저하된 시점을 이진 탐색으로 찾는 등 이전 커밋의 wheel이 필요하다면 다음 예처럼 URL에 커밋 해시를 지정하세요.

```bash
export VLLM_COMMIT=5b8c30d62b754b575e043ce2fc0dcbf8a64f6306

export VLLM_ROCM_VARIANT=$(curl -s https://wheels.vllm.ai/rocm/${VLLM_COMMIT} | \
    grep -oP 'rocm\d+' | head -1  | sed 's/%2B/+/g')

# Extract the version from the wheel URL
export VLLM_VERSION=$(curl -s https://wheels.vllm.ai/rocm/${VLLM_COMMIT}/${VLLM_ROCM_VARIANT}/vllm/ | \
    grep -oP 'vllm-\K[^-]+' | head -1  | sed 's/%2B/+/g')

# inspect the version if it is compatible with the ROCm version of your environment
echo $VLLM_ROCM_VARIANT
echo $VLLM_VERSION

uv pip install vllm==${VLLM_VERSION} \
  --extra-index-url https://wheels.vllm.ai/rocm/${VLLM_COMMIT}/${VLLM_ROCM_VARIANT} \
  --index-strategy unsafe-best-match
```

!!! warning "`pip` 사용 시 주의 사항"

    나이틀리 인덱스에서 `pip`로 설치하는 방식은 _지원하지 않습니다_. `pip`는 `--extra-index-url`과 기본 인덱스의 패키지를 합쳐 최신 버전만 선택하므로 릴리스 이전의 개발 버전을 설치하기 어렵습니다. `uv`는 [추가 인덱스를 기본 인덱스보다 우선합니다](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes).

    `pip`를 꼭 사용해야 한다면 패키지 이름에 정확한 vLLM 버전을 명시하고 웹페이지에서 확인한 사용자 지정 인덱스 URL을 지정하세요.

    ```bash
    export VLLM_COMMIT=5b8c30d62b754b575e043ce2fc0dcbf8a64f6306

    export VLLM_ROCM_VARIANT=$(curl -s https://wheels.vllm.ai/rocm/${VLLM_COMMIT} | \
        grep -oP 'rocm\d+' | head -1  | sed 's/%2B/+/g')

    # Extract the version from the wheel URL
    export VLLM_VERSION=$(curl -s https://wheels.vllm.ai/rocm/${VLLM_COMMIT}/${VLLM_ROCM_VARIANT}/vllm/ | \
        grep -oP 'vllm-\K[^-]+' | head -1  | sed 's/%2B/+/g')

    # inspect the version if it is compatible with the ROCm version of your environment
    echo $VLLM_ROCM_VARIANT
    echo $VLLM_VERSION

    pip install vllm==${VLLM_VERSION} \
    --extra-index-url https://wheels.vllm.ai/rocm/${VLLM_COMMIT}/${VLLM_ROCM_VARIANT}
    ```

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

#### 컴파일 없이 Python 코드만 빌드하기 {#python-only-build}

Python 코드만 변경한다면 컴파일 없이 vLLM을 빌드하고 설치할 수 있습니다.
코드를 수정하면 vLLM을 실행할 때 변경 사항이 반영됩니다.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
VLLM_USE_PRECOMPILED=1 python3 setup.py develop
```

이 명령은 다음 작업을 수행합니다.

1. 복제한 vLLM 저장소에서 현재 브랜치를 확인합니다.
1. main 브랜치에서 해당 브랜치의 기준 커밋을 찾습니다.
1. 현재 환경의 ROCm 버전을 감지해 호환되는 wheel
   변형을 선택합니다.
1. 기준 커밋에서 미리 빌드한 wheel을 내려받습니다.
1. 설치할 때 이 wheel의 컴파일된 라이브러리와 `vllm-rs` 바이너리를 사용합니다.

!!! note "참고"
    1. C++, HIP 또는 커널 코드를 변경했다면 Python 코드만 빌드하는 방식은 사용할 수 없습니다.
       이 방식을 쓰면 모듈을 가져올 때 라이브러리를 찾을 수 없거나
       심볼이 정의되지 않았다는 오류가 발생할 수 있습니다.
    2. 개발 브랜치를 리베이스했다면
       라이브러리가 최신 상태로 유지되도록 vLLM을 제거한 뒤
       위 명령을 다시 실행하는 것이 좋습니다.

!!! tip "Rust 프런트엔드 다시 빌드하기"
    Rust 프런트엔드 바이너리 `vllm-rs`를 다시 컴파일해야 한다면
    전체 설치 과정을 반복하지 않고 이 바이너리만 다시 빌드해 설치할 수 있습니다.

    ```bash
    ./tools/build_rust.sh          # release build
    ./tools/build_rust.sh --debug  # faster build for development
    ```

    필요한 경우 Rust 도구 모음을 설치한 다음 바이너리를 빌드하고
    `vllm/vllm-rs`에 배치합니다.

wheel을 찾을 수 없다는 오류가 발생하면 기준 커밋과 ROCm 버전에 맞는
wheel이 없을 수 있습니다. 사용 가능한 변형을
`https://wheels.vllm.ai/rocm/<commit>/`에서 확인하세요. 변형 이름은 ROCm의 주 버전과
부 버전에 따릅니다. 예를 들어 ROCm 7.2.3은 `rocm72` 변형을 사용합니다.

다음 환경 변수로 Python 코드만 빌드할 때의 동작을
세부적으로 지정할 수 있습니다.

- `VLLM_PRECOMPILED_WHEEL_LOCATION`에는 사용할 wheel의 정확한 URL이나
  로컬 파일 경로를 지정합니다. 이 값을 설정하면 다른 방식으로 wheel을
  검색하지 않습니다.
- `VLLM_PRECOMPILED_WHEEL_COMMIT`으로 미리 빌드한 wheel을 내려받을 때 사용할
  전체 커밋 해시를 직접 지정합니다.
- `VLLM_PRECOMPILED_WHEEL_VARIANT`에는 ROCm 변형의 하위 디렉터리를 지정합니다.
  예를 들어 `rocm72` 또는 `rocm101`을 사용합니다. 값을 지정하지 않으면
  시스템의 ROCm 버전에 따라 자동 감지합니다. 직접 지정한 변형은
  감지된 환경과 일치해야 합니다.

vLLM wheel에 관한 자세한 내용은
[최신 코드 설치하기](#install-the-latest-code)를 참고하세요.

!!! note "참고"
    소스 코드의 커밋 ID가 설치된 vLLM wheel의 커밋 ID와 다르면
    예상하지 못한 오류가 발생할 수 있습니다.
    소스 코드와 설치한 vLLM wheel의 커밋 ID를
    일치시키는 것이 좋습니다.
    [최신 코드 설치하기](#install-the-latest-code)에서 특정 wheel을 설치하는 방법을
    확인하세요.

#### 컴파일을 포함한 전체 빌드 {#full-build}

!!! tip "팁"
    - 다음 절차는 각 구성 요소를 검증된 버전으로 고정하는 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)를 따릅니다. 특정 단계에서 문제가 생기면 설치 절차를 담은 이 Dockerfile을 참고하세요.

0. ROCm SDK와 PyTorch를 설치합니다. `vllm/vllm-openai-rocm:base-nightly`처럼 두 가지가 이미 설치된 환경이나 Docker 이미지를 사용한다면 이 단계를 건너뛰세요.

    ROCm 10.1은 pip([TheRock](https://github.com/ROCm/TheRock))로 PyTorch 및 GPU 아키텍처에 맞는 커널과 함께 설치합니다. Python 3.14 환경에서 다음 명령을 실행하세요.

    ```bash
    # Your GPU's architecture, e.g. gfx942 for MI300 or gfx950 for MI350
    export GPU_ARCH=$(uvx --from rocm-bootstrap rocm-bootstrap-detect --unique)
    export ROCM_INDEX=https://stable.repo.amd.com/rocm/whl-next/

    pip install --index-url ${ROCM_INDEX} \
        "rocm[libraries,devel,device-${GPU_ARCH}]==10.1.0" \
        "torch[device-${GPU_ARCH}]==2.14.0+rocm10.1.0" \
        "torchvision[device-${GPU_ARCH}]==0.29.2+rocm10.1.0"
    rocm-sdk init

    # Point builds at the pip-installed ROCm SDK
    export ROCM_PATH=$(rocm-sdk path --root)
    export ROCM_HOME=${ROCM_PATH} HIP_PATH=${ROCM_PATH}
    export PATH=$(rocm-sdk path --bin):${PATH}
    ```

    !!! note "참고"
        - 검증된 `ROCM_SDK_VERSION`, `TORCH_VERSION`, `TORCHVISION_VERSION` 값은 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)에서 확인하세요.
        - 여러 GPU 아키텍처를 지원하려면 아키텍처별로 `device-<arch>` 추가 의존성을 지정하세요.

1. [ROCm용 Triton](https://github.com/ROCm/triton.git)을 설치합니다.

    [ROCm/triton](https://github.com/ROCm/triton.git)의 안내에 따라 ROCm용 Triton을 설치하세요.

    ```bash
    python3 -m pip install ninja cmake wheel pybind11
    pip uninstall -y triton
    git clone https://github.com/ROCm/triton.git
    cd triton
    git checkout $TRITON_BRANCH
    if [ ! -f setup.py ]; then cd python; fi
    python3 setup.py install
    cd ../..
    ```

    !!! note "참고"
        - 검증된 `$TRITON_BRANCH` 값은 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)에서 확인하세요.
        - Triton 빌드 중 패키지를 내려받다가 HTTP 오류가 발생하면 다시 시도하세요. 간헐적으로 발생하는 오류입니다.

2. CK 플래시 어텐션을 사용하려면 [ROCm용 FlashAttention](https://github.com/Dao-AILab/flash-attention.git)을 설치합니다(선택 사항).

    [ROCm/flash-attention](https://github.com/Dao-AILab/flash-attention#amd-rocm-support)의 안내에 따라 ROCm용 FlashAttention을 설치하세요.

    ```bash
    git clone https://github.com/Dao-AILab/flash-attention.git
    cd flash-attention
    git checkout $FA_BRANCH
    git submodule update --init
    GPU_ARCHS="${GPU_ARCH}" python3 setup.py install
    cd ..
    ```

    !!! note "참고"
        - 검증된 `$FA_BRANCH` 값은 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)에서 확인하세요.

3. 특정 브랜치나 커밋을 사용하려면 다음과 같이 AITER를 직접 빌드합니다(선택 사항).

    ```bash
    python3 -m pip uninstall -y aiter
    git clone --recursive https://github.com/ROCm/aiter.git
    cd aiter
    git checkout $AITER_BRANCH_OR_COMMIT
    git submodule sync; git submodule update --init --recursive
    # Keep the Triton installed in step 1
    AITER_USE_SYSTEM_TRITON=1 python3 setup.py develop
    ```

    !!! note "참고"
        - 목적에 맞게 `$AITER_BRANCH_OR_COMMIT`을 설정하세요.
        - 검증된 `$AITER_BRANCH_OR_COMMIT` 값은 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)에서 확인하세요.

4. EP 또는 PD 분리에 MORI를 사용하려면 다음과 같이 [MORI](https://github.com/ROCm/mori)를 설치합니다(선택 사항).

    ```bash
    pip install "setuptools_scm>=6.2"
    git clone https://github.com/ROCm/mori.git
    cd mori
    git checkout $MORI_BRANCH_OR_COMMIT
    git submodule sync; git submodule update --init --recursive
    # The ROCm SDK keeps its CMake configs for system dependencies (e.g. NUMA) under rocm_sysdeps
    CMAKE_PREFIX_PATH="${ROCM_PATH}:${ROCM_PATH}/lib/rocm_sysdeps" \
        MORI_GPU_ARCHS="gfx942;gfx950" python3 setup.py install
    ```

    !!! note "참고"
        - 목적에 맞게 `$MORI_BRANCH_OR_COMMIT`을 설정하세요.
        - 검증된 `$MORI_BRANCH_OR_COMMIT` 값은 [docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)에서 확인하세요.

5. vLLM을 빌드합니다. 다음은 ROCm 10.1에서 빌드하는 예입니다.

    ???+ console "명령어"

        ```bash
        pip install --upgrade pip

        # Install AMD SMI, which the ROCm SDK ships as sources, packaged and patched as in the vLLM image
        SDK_CORE=$(python3 -c "import _rocm_sdk_core, os; print(os.path.dirname(_rocm_sdk_core.__file__))")
        cp -r tools/vllm-rocm/amdsmi /tmp/amd_smi
        cp -r ${SDK_CORE}/share/amd_smi/amdsmi /tmp/amd_smi/
        patch -d /tmp/amd_smi -p1 -i amdsmi_wrapper.patch
        pip install /tmp/amd_smi

        # Install dependencies
        pip install -r requirements/rocm.txt

        # To build for a single architecture (e.g., MI300) for faster installation (recommended):
        export PYTORCH_ROCM_ARCH="gfx942"

        # To build vLLM for multiple arch MI210/MI250/MI300, use this instead
        # export PYTORCH_ROCM_ARCH="gfx90a;gfx942"

        python3 setup.py develop
        ```

    이 과정에는 5~10분이 걸릴 수 있습니다. 현재 ROCm에서 소스로 vLLM을 설치할 때는 `pip install .`이 동작하지 않습니다.

    !!! tip "팁"
        - 가능하면 PyTorch의 ROCm 버전과 ROCm 드라이버 버전을 일치시키세요.

!!! tip "팁"
    - MI300X(gfx942) 사용자는 [MI300X 성능 조정 가이드](https://rocm.docs.amd.com/en/latest/how-to/tuning-guides/mi300x/index.html)에서 시스템과 워크플로 수준의 성능 최적화 및 조정 방법을 확인하세요.
      vLLM 설정은 [vLLM 성능 최적화](https://rocm.docs.amd.com/en/latest/how-to/rocm-for-ai/inference-optimization/vllm-optimization.html)를 참고하세요.

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

vLLM은 배포용 Docker 이미지를 제공합니다.
이 이미지로 OpenAI 호환 서버를 실행할 수 있습니다. Docker Hub의 [vllm/vllm-openai-rocm](https://hub.docker.com/r/vllm/vllm-openai-rocm/tags)에서 받을 수 있습니다.

- `vllm/vllm-openai-rocm:latest`는 ROCm 10.1로 빌드한 안정 릴리스입니다. `latest-rocm101` 태그로도 제공합니다.
- `vllm/vllm-openai-rocm:nightly`는 최신 개발 브랜치를 ROCm 10.1로 빌드한 미리보기 버전입니다. `nightly-rocm101` 태그로도 제공합니다. 최신 기능과 수정 사항이 필요할 때 사용하세요.
- `vllm/vllm-openai-rocm:latest-rocm72`와 `nightly-rocm72`는 기존 ROCm 7.2 스택 기반의 이전 빌드이며 더 이상 업데이트하지 않습니다.
- `vllm/vllm-openai-rocm:base-nightly`와 `latest-base` 및 각각의 `-rocm101` 변형은 위 이미지에서 vLLM 자체만 제외한 것으로, ROCm 스택과 vLLM의 모든 의존성을 포함합니다. 이 태그들의 이전 빌드는 ROCm 스택만 포함했습니다([docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)).

ROCm 10.1 이미지는 zstd로 압축한 레이어를 사용합니다. 이미지를 내려받으려면 Docker 23 이상 또는 containerd 1.5 이상이 필요합니다.

```bash
docker run --rm \
    --group-add=video \
    --cap-add=SYS_PTRACE \
    --security-opt seccomp=unconfined \
    --device /dev/kfd \
    --device /dev/dri \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    --env "HF_TOKEN=$HF_TOKEN" \
    -p 8000:8000 \
    --ipc=host \
    vllm/vllm-openai-rocm:<tag> \
    --model Qwen/Qwen3-0.6B
```

Docker 이미지를 개발 환경으로 사용하려면 진입점을 바꿔 대화형 세션으로 실행할 수 있습니다.

???+ console "명령어"
    ```bash
    docker run --rm -it \
        --group-add=video \
        --cap-add=SYS_PTRACE \
        --security-opt seccomp=unconfined \
        --device /dev/kfd \
        --device /dev/dri \
        -v ~/.cache/huggingface:/root/.cache/huggingface \
        --env "HF_TOKEN=$HF_TOKEN" \
        --network=host \
        --ipc=host \
        --entrypoint /bin/bash \
        vllm/vllm-openai-rocm:<tag>
    ```

#### AMD Docker 이미지 사용하기(지원 종료 예정) {#use-amds-docker-images-deprecated}

!!! warning "지원 종료 예정"
    AMD의 Docker 이미지(`rocm/vllm`과 `rocm/vllm-dev`)는 지원 종료 예정입니다. 위에서 소개한 vLLM 프로젝트의 Docker 이미지(`vllm/vllm-openai-rocm`)로 이전하세요.

2026년 1월 20일 [vLLM의 Docker Hub 저장소](https://hub.docker.com/v2/repositories/vllm/vllm-openai-rocm/tags/)에 이미지가 공개되기 전에는 [AMD Infinity Hub의 vLLM 페이지](https://hub.docker.com/r/rocm/vllm/tags)에서
AMD Instinct MI300X™ 가속기의 추론 성능 검증에 최적화된 Docker 이미지를 미리 빌드해 제공했습니다.
AMD는 [Docker Hub](https://hub.docker.com/r/rocm/vllm-dev)를 통해 vLLM과 모든 의존성이 설치된 나이틀리 이미지도 제공했습니다. 이 이미지의 진입점은 `/bin/bash`로, vLLM 프로젝트의 Docker 이미지와 다릅니다.

!!! tip "팁"
    [AMD Instinct MI300X에서 LLM 추론 성능 검증하기](https://rocm.docs.amd.com/en/latest/how-to/performance-validation/mi300x/vllm-benchmark.html)에서
    이 이미지의 사용법을 확인하세요.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

[docker/Dockerfile.rocm](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm)과 이를 실행하는 [docker/docker-bake-rocm.hcl](https://github.com/vllm-project/vllm/blob/main/docker/docker-bake-rocm.hcl)로 소스에서 vLLM을 빌드하고 실행할 수 있습니다. Docker Buildx가 필요합니다.
이 구성은 TheRock wheel로 설치한 ROCm 10.1을 사용합니다([docker/Dockerfile.rocm_base](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile.rocm_base)). 이전 vLLM 브랜치는 ROCm 5.7~7.0을 지원합니다.

다음 명령은 ROCm 10.1에서 지원하는 모든 GPU용으로 vLLM을 빌드합니다. 이미지의 진입점은 `vllm serve`입니다. 이미 배포된 ROCm 스택과 의존성(`vllm/vllm-openai-rocm:base-nightly`)을 재사용하므로 vLLM만 컴파일합니다.

```bash
STACK_IMAGE=vllm/vllm-openai-rocm:base-nightly RUNTIME=vllm/vllm-openai-rocm:base-nightly \
    TAG=vllm/vllm-openai-rocm docker buildx bake -f docker/docker-bake-rocm.hcl vllm-openai
```

`STACK_IMAGE`와 `RUNTIME`을 생략하면 ROCm 스택과 모든 의존성도 소스에서 빌드하므로 몇 시간이 걸립니다.
사용하는 GPU용으로만 vLLM을 컴파일하려면 예를 들어 `--set vllm-openai.args.ARCH=gfx942`를 추가하세요.

ROCm 스택을 소스에서 빌드하면서 사용하는 GPU용으로만 FlashAttention을 컴파일하려면 예를 들어 `--set stack-rocm.args.FA_ROCM_ARCH=gfx942`를 추가하세요. `FA_ROCM_ARCH`를 비워 두면 `PYTORCH_ROCM_ARCH` 전체 목록을 사용합니다.

직접 빌드한 Docker 이미지로 vLLM을 실행하려면 다음 명령을 사용하세요.

```bash
docker run --rm \
    --group-add=video \
    --cap-add=SYS_PTRACE \
    --security-opt seccomp=unconfined \
    --device /dev/kfd \
    --device /dev/dri \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    --env "HF_TOKEN=$HF_TOKEN" \
    -p 8000:8000 \
    --ipc=host \
    vllm/vllm-openai-rocm <args...>
```

`vllm/vllm-openai-rocm` 인수는 실행할 이미지를 지정합니다. 이 값을 직접 빌드한 이미지의 이름(빌드 명령의 `-t` 태그)으로 바꾸세요.

Docker 이미지를 개발 환경으로 사용하려면 진입점을 바꿔 대화형 세션으로 실행할 수 있습니다.

???+ console "명령어"
    ```bash
    docker run --rm -it \
        --group-add=video \
        --cap-add=SYS_PTRACE \
        --security-opt seccomp=unconfined \
        --device /dev/kfd \
        --device /dev/dri \
        -v ~/.cache/huggingface:/root/.cache/huggingface \
        --env "HF_TOKEN=$HF_TOKEN" \
        --network=host \
        --ipc=host \
        --entrypoint bash \
        vllm/vllm-openai-rocm
    ```

--8<-- [end:build-image-from-source]
--8<-- [start:supported-features]

지원 기능은 [기능별 하드웨어 호환성 표](../../features/README.md#feature-x-hardware)에서 확인하세요.

--8<-- [end:supported-features]

<!-- upstream-blob: a2b2bf90b655c38c8aaac12bbc6bf8e2bcac07ad -->
