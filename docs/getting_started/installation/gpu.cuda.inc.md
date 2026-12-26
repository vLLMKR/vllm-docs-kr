<!-- markdownlint-disable MD041 MD051 -->
--8<-- [start:installation]

vLLM에는 미리 컴파일한 C++ 및 CUDA(13.0) 바이너리가 포함됩니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- GPU의 연산 능력(Compute Capability)이 7.5 이상이어야 합니다(예: T4, RTX20xx, A100, L4, H100, B200 등).
- vLLM이 실행 중에 일부 커널을 컴파일하므로 `gcc`와 `g++` 같은 C/C++ 컴파일러가 필요합니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

!!! note "참고"
    `conda`로 설치한 PyTorch는 `NCCL` 라이브러리를 정적으로 링크합니다. 이 때문에 vLLM에서 `NCCL`을 사용할 때 문제가 발생할 수 있습니다. 자세한 내용은 <https://github.com/vllm-project/vllm/issues/8420>을 참고하세요.

vLLM은 성능을 높이기 위해 많은 CUDA 커널을 컴파일합니다. 이 과정에서 다른 CUDA 및 PyTorch 버전과 바이너리 호환성 문제가 생깁니다. PyTorch 버전이 같아도 빌드 설정이 다르면 문제가 발생할 수 있습니다.

따라서 **새 환경**에 vLLM을 설치하는 것이 좋습니다. 다른 CUDA 버전이나 이미 설치한 PyTorch를 사용하려면 소스에서 vLLM을 빌드해야 합니다. 자세한 내용은 [아래 안내](#build-wheel-from-source)를 참고하세요.

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

```bash
uv pip install vllm --torch-backend=auto
vllm download-kernels
```

??? console "pip"
    ```bash
    # Install vLLM with CUDA 13.0.
    pip install vllm --extra-index-url https://download.pytorch.org/whl/cu130
    vllm download-kernels
    ```

`vllm download-kernels` 명령은 설치된 [FlashInfer](https://docs.flashinfer.ai/)와 CUDA 버전에 맞춰
미리 컴파일한 커널을 설치합니다. 이 커널이 없으면 vLLM은 시작할 때
커널을 다운로드하고 컴파일하며 경고를 기록합니다. 이 때문에 Ampere 세대 이상의 GPU,
**특히 Blackwell**에서는 시작 시간이 몇 분 더 걸릴 수 있습니다.
vLLM을 설치하거나 업그레이드할 때마다 해당 Python 환경에서 이 명령을 실행하세요.
직접 만든 컨테이너 이미지에서도 실행하세요. 이 명령은 GPU 없이도 실행할 수 있습니다.
커널은 FlashInfer 버전별로 제공됩니다. FlashInfer는 버전이 맞지 않는 커널을 무시하므로
업그레이드 후에는 커널도 갱신해야 합니다.
CUDA 12.9 미만을 대상으로 빌드한 PyTorch를 사용하면 `flashinfer-cubin`만 설치됩니다.
FlashInfer에서 해당 버전용 `flashinfer-jit-cache`를 배포하지 않기 때문입니다.
CUDA 버전을 직접 지정하거나 나이틀리 커널을 사용하려면
[FlashInfer CLI](https://docs.flashinfer.ai/cli.html#download-kernels)를 직접 실행하세요.

`uv`에 `--torch-backend=auto` 옵션을 지정하거나 `UV_TORCH_BACKEND=auto`를 설정하면 설치된 CUDA 드라이버 버전을 확인해 [실행 시 적절한 PyTorch 인덱스를 자동으로 선택](https://docs.astral.sh/uv/guides/integration/pytorch/#automatic-backend-selection)하므로 이 방법을 권장합니다. 특정 백엔드(예: `cu132`)를 선택하려면 `--torch-backend=cu132` 또는 `UV_TORCH_BACKEND=cu132`를 사용하세요. 작동하지 않으면 먼저 `uv self update`로 `uv`를 업데이트해 보세요.

!!! note "참고"
    NVIDIA Blackwell GPU(B200, GB200)에는 CUDA 12.8 이상이 필요합니다. PyTorch wheel도 이 조건을 충족하는지 확인하세요. PyTorch에서 제공하는 [설치 명령 선택 도구](https://pytorch.org/get-started/locally/)를 사용하면 대상 환경에 맞는 pip 명령을 확인할 수 있습니다.

vLLM 정식 릴리스의 바이너리는 기본적으로 CUDA 13.0과 PyTorch의 공개 릴리스 버전으로 컴파일합니다. 릴리스에 따라 다른 CUDA 버전용 바이너리를 함께 배포하기도 합니다. 릴리스별 CUDA 버전 목록은 `https://wheels.vllm.ai/<version>/`에서 확인할 수 있습니다. vLLM 0.33.0의 CUDA 바이너리는 CUDA 13.0(`cu130`)용만 제공합니다.

```bash
# Install vLLM with a specific CUDA version (e.g., 13.0).
export VLLM_VERSION=$(curl -s https://pypi.org/pypi/vllm/json | jq -r .info.version)
export CUDA_VARIANT=cu130 # see https://wheels.vllm.ai/${VLLM_VERSION}/ for the variants of a release
uv pip install "vllm==${VLLM_VERSION}" \
    --extra-index-url "https://wheels.vllm.ai/${VLLM_VERSION}/${CUDA_VARIANT}" \
    --torch-backend=${CUDA_VARIANT}
```

!!! note "CUDA 12"
    CUDA 12.9용 바이너리를 제공하는 마지막 릴리스는 vLLM 0.32.0입니다. 이후 릴리스는 CUDA 13용으로 빌드하므로 CUDA 13을 지원하는 NVIDIA 드라이버가 필요합니다. CUDA 12.9를 계속 사용하려면 위 명령에서 `VLLM_VERSION=0.32.0`과 `CUDA_VARIANT=cu129`를 설정해 vLLM 0.32.0을 설치하세요.

#### 최신 코드 설치하기 {#install-the-latest-code}

LLM 추론 분야는 빠르게 발전하므로 최신 코드에 아직 출시되지 않은 버그 수정, 성능 개선, 새 기능이 포함될 수 있습니다. 다음 릴리스를 기다리지 않고 최신 코드를 사용해 볼 수 있도록 vLLM은 `v0.5.3`부터 커밋마다 <https://wheels.vllm.ai/nightly>에 wheel을 제공합니다. 다음 인덱스 중에서 선택할 수 있습니다.

- `https://wheels.vllm.ai/nightly`에는 `main` 브랜치의 최신 커밋으로 빌드한 기본 변형이 있습니다. `VLLM_MAIN_CUDA_VERSION`에 지정된 CUDA 버전을 사용하며 현재는 CUDA 13.2입니다.
- `https://wheels.vllm.ai/nightly/<variant>`에는 `cpu`, `xpu` 등 다른 변형이 있습니다. 일관성을 위해 기본 변형(`cu132`)에도 하위 디렉터리가 있습니다. `cu129`와 `cu130` 하위 디렉터리에는 더 이상 새 빌드가 올라오지 않습니다.

나이틀리 인덱스에서 설치하려면 다음 명령을 실행하세요.

```bash
uv pip install -U vllm \
    --torch-backend=auto \
    --extra-index-url https://wheels.vllm.ai/nightly # add variant subdirectory here if needed
```

!!! warning "`pip` 사용 시 주의 사항"

    나이틀리 인덱스에서 `pip`로 설치하는 방식은 _지원하지 않습니다_. `pip`는 `--extra-index-url`과 기본 인덱스의 패키지를 합쳐 가장 최신 버전만 선택하므로 정식 릴리스보다 앞선 개발 버전을 설치하기 어렵습니다. `uv`는 [기본 인덱스보다 추가 인덱스에 높은 우선순위](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes)를 부여합니다.

    꼭 `pip`를 사용해야 한다면 웹페이지에서 wheel 파일의 전체 URL을 확인해 직접 지정하세요.

    ```bash
    pip install -U https://wheels.vllm.ai/2f3f441f84bd5b35ec8aa9fcfffb540f107da8a7/vllm-0.23.1rc1.dev901%2Bg2f3f441f8-cp38-abi3-manylinux_2_28_x86_64.whl # current nightly build (the filename will change!)
    pip install -U https://wheels.vllm.ai/${VLLM_COMMIT}/vllm-0.23.1rc1.dev901%2Bg2f3f441f8-cp38-abi3-manylinux_2_28_x86_64.whl # from specific commit
    ```

##### 특정 커밋 설치하기 {#install-specific-revisions}

동작이 바뀌거나 성능이 저하된 시점을 이진 탐색으로 찾는 등 이전 커밋의 wheel이 필요할 때는 URL에 커밋 해시를 지정하세요.

```bash
export VLLM_COMMIT=72d9c316d3f6ede485146fe5aabd4e61dbc59069 # use full commit hash from the main branch
uv pip install vllm \
    --torch-backend=auto \
    --extra-index-url https://wheels.vllm.ai/${VLLM_COMMIT} # add variant subdirectory here if needed
```

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

#### 컴파일 없이 Python 코드만 빌드하기 {#python-only-build}

Python 코드만 수정한다면 컴파일 없이 vLLM을 빌드하고 설치할 수 있습니다. `uv pip`의 [`--editable` 옵션](https://docs.astral.sh/uv/pip/packages/#editable-packages)을 사용하면 코드를 수정한 내용이 vLLM을 실행할 때 반영됩니다.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
VLLM_USE_PRECOMPILED=1 uv pip install --editable . --torch-backend=auto
vllm download-kernels
```

설치 명령은 다음 작업을 수행합니다.

1. 복제한 vLLM 저장소에서 현재 브랜치를 확인합니다.
1. `main` 브랜치에서 해당 브랜치의 기준 커밋을 찾습니다.
1. 기준 커밋에서 미리 빌드한 wheel을 다운로드합니다.
1. 설치할 때 이 wheel의 컴파일된 라이브러리와 `vllm-rs` 바이너리를 사용합니다.

!!! note "참고"
    1. C++이나 커널 코드를 수정했다면 Python 코드만 빌드하는 방식을 사용할 수 없습니다. 이 방식을 사용하면 모듈을 가져올 때 라이브러리를 찾을 수 없거나 심볼이 정의되지 않았다는 오류가 발생합니다.
    2. 개발 브랜치를 리베이스했다면 최신 라이브러리를 사용하도록 vLLM을 제거한 후 위 명령을 다시 실행하는 것이 좋습니다.

!!! tip "Rust 프런트엔드 다시 빌드하기"
    Rust 프런트엔드 바이너리인 `vllm-rs`를 다시 컴파일해야 한다면 pip로 전체 패키지를 다시 설치하지 않고 바이너리만 빌드해 설치할 수 있습니다.

    ```bash
    ./tools/build_rust.sh          # release build
    ./tools/build_rust.sh --debug  # faster build for development
    ```

    이 명령은 필요에 따라 Rust 도구 모음을 설치하고 바이너리를 빌드한 다음 `vllm/vllm-rs`에 저장합니다.

    `VLLM_USE_RUST_FRONTEND=1`을 설정한 경우, 현재 체크아웃의 `rust/`가 패키지에 포함된 `vllm/vllm-rs`를 빌드한 커밋의 내용과 다르면 `vllm serve`가 시작할 때 경고를 표시합니다. 예를 들어 `VLLM_USE_PRECOMPILED=1`로 설치한 브랜치에서 `rust/`를 수정하면 경고가 나타납니다. 위 방법으로 바이너리를 다시 빌드하세요.

커밋이 `main`에 반영된 후 wheel이 배포되기까지는 한두 시간이 걸립니다.
현재 브랜치와 업스트림 `main`의 공통 조상 커밋(merge-base)에 해당하는 wheel이 아직 없으면
설치 프로그램은 최대 20개 커밋을 거슬러 올라가 wheel이 있는 가장 가까운 커밋을 사용합니다.
해당 커밋과 공통 조상 커밋 사이에 컴파일 대상 소스나 빌드 설정(`csrc/`, `cmake/`, `CMakeLists.txt`,
`pyproject.toml`, `vllm/_custom_ops.py`)이 바뀌었다면 오류와 함께 설치를 중단합니다.
`rust/` 또는 `setup.py`가 바뀌었다면 경고를 표시합니다. 이 검사는 소스 수준에서 이루어지며
바이너리 호환성을 보장하지 않습니다.

`VLLM_PRECOMPILED_WHEEL_LOCATION`을 설정하거나 `VLLM_PRECOMPILED_WHEEL_COMMIT`에
전체 SHA를 지정하면 이 검색과 검사를 건너뜁니다.

다음 환경 변수로 Python 코드만 빌드할 때의 동작을 제어할 수 있습니다.

- `VLLM_PRECOMPILED_WHEEL_LOCATION`으로 미리 컴파일한 wheel의 정확한 URL이나 로컬 파일 경로를 지정합니다. 다른 wheel 검색 절차는 모두 건너뜁니다.
- `VLLM_PRECOMPILED_WHEEL_COMMIT`으로 미리 컴파일한 wheel을 다운로드할 커밋을 직접 지정합니다. 40자 전체 SHA를 사용해야 합니다.
- `VLLM_PRECOMPILED_WHEEL_VARIANT`로 나이틀리 인덱스에서 사용할 변형의 하위 디렉터리(예: `cu132`, `cpu`)를 지정합니다. 지정하지 않으면 PyTorch 또는 nvidia-smi에서 확인한 시스템의 CUDA 버전을 기반으로 변형을 자동 감지합니다. `VLLM_MAIN_CUDA_VERSION`을 설정해 버전을 직접 지정할 수도 있습니다.

vLLM wheel에 관한 자세한 내용은 [최신 코드 설치하기](#install-the-latest-code)를 참고하세요.

!!! note "참고"
    소스 코드의 커밋 ID와 최신 vLLM wheel의 커밋 ID가 다르면 예기치 않은 오류가 발생할 수 있습니다.
    설치한 vLLM wheel과 커밋 ID가 같은 소스 코드를 사용하는 것이 좋습니다. 특정 wheel을 설치하는 방법은 [최신 코드 설치하기](#install-the-latest-code)를 참고하세요.

#### 컴파일을 포함한 전체 빌드 {#full-build}

!!! warning "CUDA Toolkit 요구 사항"
    소스에서 vLLM CUDA 확장을 빌드하려면 CUDA Toolkit 12.8 이상이 필요합니다.
    CUDA 12.8 지원은 중단 예정이며 향후 릴리스에서 제거됩니다.
    DeepGEMM, FlashMLA, DeepSelect에는 CUDA 12.9 이상이 필요합니다.

!!! note "컴파일러 요구 사항"
    소스에서 빌드하려면 GCC/G++ 13 이상이 필요합니다([#58158](https://github.com/vllm-project/vllm/issues/58158)).
    vLLM 기본 이미지의 기반인 Ubuntu 24.04에는 GCC 13이 기본으로 포함됩니다.

C++ 또는 CUDA 코드를 수정하려면 소스에서 vLLM을 빌드해야 합니다. 빌드에는 몇 분 정도 걸릴 수 있습니다.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
uv pip install -e . --torch-backend=auto
```

!!! note "CUDA 아키텍처와 PTX 플래그"
    vLLM은 빌드 시간과 wheel 크기를 최적화하기 위해 소스 파일별로 CUDA 아키텍처를 정규화합니다. 일반 확장 빌드 대상에서는 `TORCH_CUDA_ARCH_LIST`의 전역 `+PTX` 요청(예: `TORCH_CUDA_ARCH_LIST="8.0+PTX"`)을 무시합니다. vLLM은 PTX가 필요한 특정 내부 커널에 한해 PTX를 생성합니다.

    일반 아키텍처나 아키텍처 제품군을 요청하면 vLLM은 커널이 선언한 대상 중 요청에 맞는 대상을 우선합니다. 같은 빌드에서 다른 장치용으로 이미 선택한 제품군 이미지가 호환되면 재사용할 수 있습니다. 예를 들어 `10.0f`를 선언한 커널은 `10.0`과 `10.7` 모두에 해당 이미지를 사용할 수 있습니다. `10.7a`처럼 특정 아키텍처를 명시하면 호환되는 제품군 코드를 해당 아키텍처에 맞춰 컴파일합니다. 일반 아키텍처를 요청하면 동일한 연산 능력에 해당하는 일반 커널 변형이 있는 경우 이를 함께 유지하므로 특화 코드와 함께 일반 코드의 전방 호환성도 확보할 수 있습니다.

!!! tip "팁"
    소스에서 빌드할 때는 컴파일할 코드가 많습니다. 빌드를 반복한다면 컴파일 결과를 캐시하는 것이 효율적입니다.

    예를 들어 `conda install ccache` 또는 `apt install ccache` 명령으로 [ccache](https://github.com/ccache/ccache)를 설치할 수 있습니다.
    `which ccache` 명령으로 `ccache` 바이너리를 찾을 수 있으면 빌드 시스템에서 자동으로 사용합니다. 첫 빌드 이후에는 빌드 속도가 훨씬 빨라집니다.

    `pip install -e .`과 함께 `ccache`를 사용하려면 `CCACHE_NOHASHDIR="true" pip install --no-build-isolation -e .`을 실행하세요. `pip`가 빌드할 때마다 임의의 이름으로 새 폴더를 만들기 때문에 `ccache`가 같은 파일을 빌드하는지 인식하지 못합니다.

    [sccache](https://github.com/mozilla/sccache)는 `ccache`와 비슷하게 작동하며 원격 저장소에 캐시를 보관할 수도 있습니다.
    vLLM의 `sccache` 원격 저장소를 사용하려면 환경 변수 `SCCACHE_BUCKET=vllm-build-sccache SCCACHE_REGION=us-west-2 SCCACHE_S3_NO_CREDENTIALS=1`을 설정하세요. `SCCACHE_IDLE_TIMEOUT=0`도 함께 설정하는 것이 좋습니다.

!!! note "커널 개발 속도 높이기"
    C++/CUDA 커널을 자주 수정한다면 처음에 `uv pip install -e .`로 설치한 후 [증분 컴파일 워크플로](../../contributing/incremental_build.md)를 사용해 보세요. 수정한 커널 코드만 다시 빌드하므로 훨씬 빠릅니다.

##### 이미 설치한 PyTorch 사용하기 {#use-an-existing-pytorch-installation}

나이틀리 빌드나 직접 만든 빌드 등 기본 빌드와 다른 PyTorch로 vLLM을 빌드할 때는 `uv`로 PyTorch 의존성을 설치하기 어려울 수 있습니다.

이미 설치한 PyTorch로 vLLM을 빌드하려면 다음 명령을 실행하세요.

```bash
# install PyTorch first, either from PyPI or from source
git clone https://github.com/vllm-project/vllm.git
cd vllm
python tools/use_existing_torch.py
uv pip install -r requirements/build/cuda.txt
uv pip install --no-build-isolation -e .
```

가상 환경을 만들고 관리할 때 `uv`만 사용한다면 특정 패키지의 빌드 격리를 해제하는 [`uv` 전용 기능](https://docs.astral.sh/uv/concepts/projects/config/#disabling-build-isolation)을 사용할 수도 있습니다.
vLLM에서는 이 기능으로 `torch`를 빌드 격리 해제 대상으로 지정할 수 있습니다.

```bash
# install PyTorch first, either from PyPI or from source
git clone https://github.com/vllm-project/vllm.git
cd vllm
# pip install -e . does not work directly, only uv can do this
uv pip install -e .
```

##### 로컬 CUTLASS로 컴파일하기 {#use-the-local-cutlass-for-compilation}

현재 vLLM은 빌드를 시작하기 전에 GitHub에서 CUTLASS 코드를 가져옵니다.
로컬에 있는 CUTLASS를 사용하려면 환경 변수 `VLLM_CUTLASS_SRC_DIR`에 로컬 CUTLASS 디렉터리 경로를 지정하세요.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
VLLM_CUTLASS_SRC_DIR=/path/to/cutlass uv pip install -e . --torch-backend=auto
```

##### 문제 해결 {#troubleshooting}

시스템 과부하를 방지하려면 환경 변수 `MAX_JOBS`로 동시에 실행할 컴파일 작업 수를
제한할 수 있습니다. 다음은 설정 예시입니다.

```bash
export MAX_JOBS=6
uv pip install -e .
```

이 설정은 특히 자원이 부족한 시스템에서 빌드할 때 유용합니다. 예를 들어 WSL은 [기본적으로 전체 메모리의 50%만 할당](https://learn.microsoft.com/en-us/windows/wsl/wsl-config#main-wsl-settings)하므로 `export MAX_JOBS=1`을 실행하면 여러 파일을 동시에 컴파일하다가 메모리가 부족해지는 상황을 방지할 수 있습니다.
다만 빌드 시간은 훨씬 길어집니다.

vLLM 빌드에 문제가 있다면 NVIDIA PyTorch Docker 이미지를 사용하는 것도 좋습니다.

```bash
# Use `--ipc=host` to make sure the shared memory is large enough.
docker run \
    --gpus all \
    -it \
    --rm \
    --ipc=host nvcr.io/nvidia/pytorch:23.10-py3
```

Docker를 사용하지 않으려면 CUDA Toolkit 전체를 설치하는 것이 좋습니다. [공식 웹사이트](https://developer.nvidia.com/cuda-toolkit-archive)에서 다운로드해 설치할 수 있습니다. 설치한 후 환경 변수 `CUDA_HOME`에 CUDA Toolkit 설치 경로를 지정하고 `PATH`에서 `nvcc` 컴파일러를 찾을 수 있는지 확인하세요. 다음은 설정 예시입니다.

```bash
export CUDA_HOME=/usr/local/cuda
export PATH="${CUDA_HOME}/bin:$PATH"
```

다음 명령으로 CUDA Toolkit이 올바르게 설치되었는지 간단히 확인할 수 있습니다.

```bash
nvcc --version # verify that nvcc is in your PATH
${CUDA_HOME}/bin/nvcc --version # verify that nvcc is in your CUDA_HOME
```

#### 지원하지 않는 운영체제에서 빌드하기 {#unsupported-os-build}

vLLM의 모든 기능을 사용하려면 Linux가 필요합니다. macOS 등 다른 운영체제에서도 개발 편의를 위해 모듈을 가져올 수 있도록 빌드할 수 있습니다. Linux 이외의 운영체제에서는 바이너리가 컴파일되지 않으며 실행할 수도 없습니다.

설치 전에 다음과 같이 환경 변수 `VLLM_TARGET_DEVICE`를 `empty`로 설정하세요.

```bash
export VLLM_TARGET_DEVICE=empty
uv pip install -e .
```

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

vLLM은 배포용 공식 Docker 이미지를 제공합니다.
이 이미지로 OpenAI 호환 서버를 실행할 수 있습니다. Docker Hub에서 [vllm/vllm-openai](https://hub.docker.com/r/vllm/vllm-openai/tags)를 내려받으세요.

기본 CUDA 릴리스 이미지는 Ubuntu 24.04를 사용합니다.
별도의 `-ubuntu2404` 릴리스 태그는 더 이상 배포하지 않습니다.
`latest-ubuntu2404`와 `v<version>-ubuntu2404` 대신 `latest` 또는 `v<version>`을 사용하세요.
아키텍처를 지정할 때는 `latest-x86_64`, `latest-aarch64`, `v<version>-x86_64` 또는
`v<version>-aarch64`를 사용하세요.

```bash
docker run --runtime nvidia --gpus all \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    --env "HF_TOKEN=$HF_TOKEN" \
    -p 8000:8000 \
    --ipc=host \
    vllm/vllm-openai:latest \
    --model Qwen/Qwen3-0.6B
```

이 이미지는 [Podman](https://podman.io/) 등 다른 컨테이너 엔진에서도 사용할 수 있습니다.

```bash
podman run --device nvidia.com/gpu=all \
-v ~/.cache/huggingface:/root/.cache/huggingface \
--env "HF_TOKEN=$HF_TOKEN" \
-p 8000:8000 \
--ipc=host \
docker.io/vllm/vllm-openai:latest \
--model Qwen/Qwen3-0.6B
```

이미지 태그(`vllm/vllm-openai:latest`) 뒤에 필요한 [엔진 인자](https://docs.vllm.ai/en/latest/configuration/engine_args/)를 추가할 수 있습니다.

!!! note "참고"
    `ipc=host` 또는 `--shm-size` 플래그를 사용하면 컨테이너에서
    호스트의 공유 메모리에 접근할 수 있습니다. vLLM이 사용하는 PyTorch는 내부적으로 공유 메모리를 통해
    프로세스 간에 데이터를 공유합니다. 특히 텐서 병렬화로 추론할 때 공유 메모리를 사용합니다.

!!! note "참고"
    라이선스 문제를 방지하기 위해 선택적 의존성은 포함하지 않습니다(예: <https://github.com/vllm-project/vllm/issues/8030>).

    이러한 의존성이 필요하다면 라이선스 약관에 동의한 후
    기본 이미지에 의존성을 설치하는 레이어를 추가한 Dockerfile을 작성하세요.

    ```Dockerfile
    FROM vllm/vllm-openai:v0.11.0

    # e.g. install the `audio` optional dependencies
    # NOTE: Make sure the version of vLLM matches the base image!
    RUN uv pip install --system vllm[audio]==0.11.0
    ```

!!! tip "팁"
    일부 새 모델은 [HF Transformers](https://github.com/huggingface/transformers)의 main 브랜치에서만 사용할 수 있습니다.

    `transformers` 개발 버전을 사용하려면 기본 이미지에
    소스에서 코드를 설치하는 레이어를 추가한 Dockerfile을 작성하세요.

    ```Dockerfile
    FROM vllm/vllm-openai:latest

    RUN uv pip install --system git+https://github.com/huggingface/transformers.git
    ```

#### 이전 버전의 CUDA 드라이버가 설치된 시스템에서 실행하기 {#running-on-systems-with-older-cuda-drivers}

vLLM Docker 이미지에는 [CUDA 호환성 라이브러리](https://docs.nvidia.com/deploy/cuda-compatibility/index.html)가 미리 설치되어 있습니다. 덕분에 이미지에 사용된 CUDA Toolkit 버전이 요구하는 것보다 오래된 NVIDIA 드라이버가 설치된 시스템에서도 vLLM을 실행할 수 있습니다. 이 기능은 NVIDIA의 일부 전문가용 및 데이터 센터용 GPU에서만 지원합니다.

CUDA 13에는 R580 이상 드라이버가 필요하므로 일반 모드에서 CUDA 13 이미지를 실행하려면 호스트에 Linux 4.15 이상 커널이 필요합니다. 호환 모드는 R535와 R570 호스트 드라이버를 지원합니다. R535는 Linux 3.10부터 사용할 수 있고 R570은 여전히 Linux 4.15 이상이 필요합니다. 컨테이너의 사용자 공간을 Ubuntu 24.04로 업그레이드해도 드라이버가 요구하는 최소 커널 버전은 바뀌지 않습니다. NVIDIA의 [전방 호환성 표](https://docs.nvidia.com/deploy/cuda-compatibility/forward-compatibility.html#use-the-right-cuda-forward-compatibility-package), [R535 요구 사항](https://download.nvidia.com/XFree86/Linux-x86_64/535.104.05/README/minimumrequirements.html), [R580 요구 사항](https://download.nvidia.com/XFree86/Linux-x86_64/580.76.05/README/minimumrequirements.html)을 참고하세요.

이 기능을 활성화하려면 컨테이너를 실행할 때 환경 변수 `VLLM_ENABLE_CUDA_COMPATIBILITY`를 `1` 또는 `true`로 설정하세요.

```bash
docker run --runtime nvidia --gpus all \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    -p 8000:8000 \
    --env "HF_TOKEN=<secret>" \
    --env "VLLM_ENABLE_CUDA_COMPATIBILITY=1" \
    vllm/vllm-openai <args...>
```

이렇게 하면 PyTorch와 다른 의존성을 불러오기 전에 `LD_LIBRARY_PATH`가 호환성 라이브러리를 가리키도록 자동으로 설정됩니다.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

저장소에서 제공하는 [docker/Dockerfile](https://github.com/vllm-project/vllm/blob/main/docker/Dockerfile)로 소스에서 vLLM을 빌드하고 실행할 수 있습니다. vLLM을 빌드하려면 다음 명령을 실행하세요.

```bash
# optionally specifies: --build-arg max_jobs=8 --build-arg nvcc_threads=2
DOCKER_BUILDKIT=1 docker build . \
    --target vllm-openai \
    --tag vllm/vllm-openai \
    --file docker/Dockerfile
```

!!! note "참고"
    vLLM은 최대한 다양한 환경에 배포할 수 있도록 기본적으로 모든 GPU 유형을 대상으로 빌드합니다.
    현재 GPU 유형만 대상으로 빌드한다면 `--build-arg torch_cuda_arch_list=""`를 추가해
    아키텍처 선택을 PyTorch에 맡길 수 있습니다. 이 경우 컨테이너 빌드 중에 GPU가 보여야 합니다.
    일반적인 Docker BuildKit 빌드에서는 GPU가 노출되지 않으므로 PyTorch가 자체 기본 아키텍처 목록을 사용합니다.

    Docker 대신 Podman을 사용한다면
    [알려진 문제](https://github.com/containers/buildah/discussions/4184)를 피하기 위해 `podman build` 명령에 `--security-opt label=disable`을 추가해 SELinux 레이블 지정을 비활성화해야 할 수 있습니다.

!!! note "참고"
    C++이나 CUDA 커널 코드를 수정하지 않았다면 미리 컴파일한 wheel로 Docker 빌드 시간을 크게 줄일 수 있습니다.

    *   **기능 활성화** — 빌드 인자 `--build-arg VLLM_USE_PRECOMPILED="1"`을 추가하세요.
    *   **동작 방식** — 기본적으로 vLLM은 업스트림 `main` 브랜치와의 공통 조상 커밋을 기준으로 [나이틀리 빌드](https://docs.vllm.ai/en/latest/contributing/ci/nightly_builds/)에서 적절한 wheel을 자동으로 찾습니다.
    *   **커밋 지정** — 특정 커밋의 wheel을 사용하려면 `--build-arg VLLM_PRECOMPILED_WHEEL_COMMIT=<commit_hash>` 인자를 지정하세요.

    이 인자들은 [소스에서 wheel 빌드하기](https://docs.vllm.ai/en/latest/contributing/ci/nightly_builds/#precompiled-wheels-usage)의 ‘컴파일 없이 Python 코드만 빌드하기’ 절에서 설명하는 설정과 비슷합니다. 자세한 내용은 해당 절을 참고하세요.

#### Arm64/aarch64용 vLLM Docker 이미지 소스에서 빌드하기 {#building-vllms-docker-image-from-source-for-arm64aarch64}

NVIDIA Grace-Hopper와 Grace-Blackwell 같은 aarch64 시스템용 Docker 컨테이너를 빌드할 수 있습니다. arm64용으로 빌드하려면 `--platform "linux/arm64"` 플래그를 사용하세요.

!!! note "참고"
    여러 모듈을 컴파일해야 하므로 시간이 걸릴 수 있습니다. 빌드 속도를 높이려면 `--build-arg max_jobs=`와 `--build-arg nvcc_threads=`
    플래그를 사용하는 것이 좋습니다. 효과를 극대화하려면 `max_jobs`를 `nvcc_threads`보다 훨씬 크게 설정하세요.
    병렬 작업은 메모리를 많이 사용할 수 있으므로 아래 예시를 참고해 메모리 사용량을 확인하세요.

??? console "명령어"

    ```bash
    # Example of building on Nvidia GH200 server. (Memory usage: ~15GB, Build time: ~1475s / ~25 min, Image size: 6.93GB)
    DOCKER_BUILDKIT=1 docker build . \
    --file docker/Dockerfile \
    --target vllm-openai \
    --platform "linux/arm64" \
    -t vllm/vllm-gh200-openai:latest \
    --build-arg max_jobs=66 \
    --build-arg nvcc_threads=2 \
    --build-arg BUILD_BASE_IMAGE=pytorch/manylinuxaarch64-builder:cuda13.2-9f3983c9d680f3cc243dfa0524efcb881be7869e \
    --build-arg torch_cuda_arch_list="9.0 10.0+PTX"
    ```

(G)B300에서는 다음 명령과 같이 CUDA 13을 사용하는 것이 좋습니다.

??? console "명령어"

    ```bash
    DOCKER_BUILDKIT=1 docker build \
    --build-arg CUDA_VERSION=13.2.1 \
    --build-arg BUILD_BASE_IMAGE=pytorch/manylinuxaarch64-builder:cuda13.2-9f3983c9d680f3cc243dfa0524efcb881be7869e \
    --build-arg max_jobs=256 \
    --build-arg nvcc_threads=2 \
    --build-arg torch_cuda_arch_list='9.0 10.0+PTX' \
    --platform "linux/arm64" \
    --tag vllm/vllm-gb300-openai:latest \
    --target vllm-openai \
    -f docker/Dockerfile \
    .
    ```

!!! note "참고"
    x86_64 시스템 등 ARM 이외의 호스트에서 `linux/arm64` 이미지를 빌드하려면 QEMU로 교차 컴파일할 수 있도록 시스템을 설정해야 합니다. 그러면 호스트에서 ARM64 실행 환경을 에뮬레이션할 수 있습니다.

    호스트에서 다음 명령을 실행해 QEMU 사용자 모드 정적 핸들러를 등록하세요.

    ```bash
    docker run --rm --privileged multiarch/qemu-user-static --reset -p yes
    ```

    QEMU를 설정한 후에는 `docker build` 명령에 `--platform "linux/arm64"` 플래그를 사용할 수 있습니다.

#### [미리 보기] NVIDIA Rubin GPU 아키텍처용 vLLM Docker 이미지 소스에서 빌드하기 {#preview-building-vllms-docker-image-from-source-for-nvidia-rubin-gpu-architecture}

Rubin용 빌드를 활성화하려면 `INSTALL_RUBIN_PRERELEASE=true`를 설정하세요.

버전이 고정된 PyTorch 나이틀리 빌드에 필요한 Triton 버전인
`triton==3.9.0+gitb7ddcf86`(Triton 3.9.0 릴리스)을
PyTorch 나이틀리 인덱스에서 설치합니다. 이 버전은 LLVM의 SM100 대상을 통해 SM107 코드를 저수준 코드로 변환하므로
VR200과 R100에서 vLLM의 기본 컴파일 모드를 사용할 수 있습니다.
아래의 ptxas 13.5.37 관련 경고를 참고하세요.

`FINAL_BASE_IMAGE`에는 여러 아키텍처를 지원하는 공개 이미지
`nvidia/cuda:13.5.0-base-ubuntu24.04`를 사용하세요. `NCCL_VERSION`은
Rubin(SM107)을 처음 지원한 NCCL 릴리스인 2.32.3 이상으로 설정하세요.
`BUILD_BASE_IMAGE`에는 CPU에 따라 다음 이미지를 사용하세요.

- x86_64 CPU용 이미지 — `pytorch/manylinux2_28-builder:cuda13.5`
- ARM64/AArch64 CPU용 이미지 — `pytorch/manylinuxaarch64-builder:cuda13.5`

`requirements/rubin-prerelease.txt`는 PyTorch 버전을 cu135 나이틀리 빌드로 고정합니다. PyTorch에서
torchvision과 torchaudio의 cu135 빌드를 아직 배포하지 않으므로 두 패키지는 같은 날짜의 cu134
나이틀리 빌드를 사용합니다. `CUDA_VERSION`을 최종 이미지의 CUDA 버전(13.5)으로 설정하세요.
런타임 단계에서 해당 버전의 CUDA 패키지를 설치합니다.

아래 명령은 `torch_cuda_arch_list=10.7`을 지정해 Rubin만 대상으로 빌드합니다.
vLLM은 호환되는 SM100 제품군 커널을 재사용하고 SM107을 대상으로
Rubin 전용 커널을 빌드합니다. 다른 GPU용으로도 빌드하려면 같은 빌드 인자에
해당 GPU의 연산 능력 값을 추가하세요.

??? console "ARM64/AArch64 빌드 명령어"

    ```bash
    docker buildx build --progress=plain --load \
      --file docker/Dockerfile \
      --target vllm-openai \
      --platform "linux/arm64" \
      --tag "vllm/vllm-rubin-openai:prerelease-cu135-public-arm64" \
      --build-arg max_jobs="$(nproc)" \
      --build-arg nvcc_threads=2 \
      --build-arg RUN_WHEEL_CHECK=false \
      --build-arg INSTALL_RUBIN_PRERELEASE=true \
      --build-arg CUDA_VERSION=13.5 \
      --build-arg torch_cuda_arch_list=10.7 \
      --build-arg BUILD_BASE_IMAGE="pytorch/manylinuxaarch64-builder:cuda13.5" \
      --build-arg FINAL_BASE_IMAGE="nvidia/cuda:13.5.0-base-ubuntu24.04" \
      --build-arg NCCL_VERSION=2.32.3 \
      .
    ```

??? console "x86_64 빌드 명령어"

    ```bash
    docker buildx build --progress=plain --load \
      --file docker/Dockerfile \
      --target vllm-openai \
      --platform "linux/amd64" \
      --tag "vllm/vllm-rubin-openai:prerelease-cu135-public-amd64" \
      --build-arg max_jobs="$(nproc)" \
      --build-arg nvcc_threads=2 \
      --build-arg RUN_WHEEL_CHECK=false \
      --build-arg INSTALL_RUBIN_PRERELEASE=true \
      --build-arg CUDA_VERSION=13.5 \
      --build-arg torch_cuda_arch_list=10.7 \
      --build-arg BUILD_BASE_IMAGE="pytorch/manylinux2_28-builder:cuda13.5" \
      --build-arg FINAL_BASE_IMAGE="nvidia/cuda:13.5.0-base-ubuntu24.04" \
      --build-arg NCCL_VERSION=2.32.3 \
      .
    ```

!!! note "참고"
    `RUN_WHEEL_CHECK=false`는 이 비공개 스테이징 이미지에서 PyPI 배포용
    패키지 크기 제한 검사만 비활성화합니다.

!!! warning "경고"
    R620 이상 드라이버가 설치된 호스트에서 이미지를 실행하세요. 이전 드라이버를 사용하면
    NVIDIA Container Toolkit이 이미지에 포함된 CUDA 13.5 전방 호환성 드라이버를
    대신 불러옵니다. R610 호스트에서는 이 드라이버가 GPU 간 CUDA 피어 접근을
    지원하지 않는다고 보고하므로 torch 대칭 메모리와 FlashInfer 올리듀스
    융합이 NCCL을 대신 사용합니다. 따라서 R620 드라이버를 직접 사용할 때와
    서빙 성능이 달라집니다. 이미지의 `NVIDIA_REQUIRE_CUDA`에 R570과 R590 드라이버가
    명시되어 있지 않으므로 이 드라이버에서는 툴킷이 이미지 실행을 거부합니다.

!!! warning "경고"
    CUDA 13.5.0의 ptxas(13.5.37)는 일부 `sm_107a` 코드를 경고 없이 잘못 컴파일합니다.
    이 때문에 VR200과 R100에서 모델 출력이 손상될 수 있습니다. FlashInfer를 가져오면
    Triton이 `PATH`에 있는 `ptxas`를 사용하도록 설정되는데, 이 이미지에는
    문제가 있는 버전이 들어 있습니다. 수정된 ptxas가 배포될 때까지 다음 옵션을 지정해
    Triton이 자체 wheel에 포함된 `ptxas-blackwell` 13.4를 계속 사용하도록 이미지를 실행하세요.

    ```bash
    --env "TRITON_PTXAS_BLACKWELL_PATH=/usr/local/lib/python3.14/dist-packages/triton/backends/nvidia/bin/ptxas-blackwell"
    ```

    이 경로는 기본 `PYTHON_VERSION`(3.14)을 기준으로 합니다. Triton은
    SM90 이상인 모든 GPU에서 이 ptxas를 사용합니다.

#### 직접 빌드한 vLLM Docker 이미지 사용하기 {#use-the-custom-built-vllm-docker-image}

직접 빌드한 Docker 이미지로 vLLM을 실행하려면 다음 명령을 사용하세요.

```bash
docker run --runtime nvidia --gpus all \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    -p 8000:8000 \
    --env "HF_TOKEN=<secret>" \
    vllm/vllm-openai <args...>
```

`vllm/vllm-openai` 인자는 실행할 이미지를 지정합니다. 직접 빌드한 이미지의 이름(빌드 명령의 `-t` 태그)으로 바꾸세요.

!!! note "참고"
    **버전 0.4.1과 0.4.2에만 해당합니다.** 이 버전의 vLLM Docker 이미지는 실행 중에 root 사용자의 홈 디렉터리에 있는 라이브러리(`/root/.config/vllm/nccl/cu12/libnccl.so.2.18.1`)를 불러와야 하므로 root 사용자로 실행해야 합니다. 다른 사용자로 컨테이너를 실행한다면 먼저 해당 사용자가 접근할 수 있도록 라이브러리와 모든 상위 디렉터리의 권한을 변경한 다음 환경 변수 `VLLM_NCCL_SO_PATH=/root/.config/vllm/nccl/cu12/libnccl.so.2.18.1`을 설정해 vLLM을 실행해야 할 수 있습니다.

--8<-- [end:build-image-from-source]
--8<-- [start:supported-features]

기능별 지원 여부는 [기능 및 하드웨어 호환성 표](../../features/README.md#feature-x-hardware)를 참고하세요.

--8<-- [end:supported-features]

<!-- upstream-blob: 1127905d1e1fa1fe508579173f53d7447732d4cb -->
