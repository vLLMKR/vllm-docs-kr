---
toc_depth: 3
---

# GPU

vLLM은 여러 종류의 GPU를 지원하는 Python 라이브러리입니다. 사용할 GPU를 선택하면 제조사별 설치 방법을 확인할 수 있습니다.

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:installation"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:installation"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:installation"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:installation"

## 요구 사항 {#requirements}

- 운영체제는 Linux입니다.
- Python 3.11~3.14가 필요합니다.

!!! note "참고"
    vLLM은 Windows에서 직접 실행할 수 없습니다. Windows에서는 호환되는 Linux 배포판을 Linux용 Windows 하위 시스템(WSL)에 설치하거나 [vllm-windows](https://github.com/SystemPanic/vllm-windows)처럼 커뮤니티가 관리하는 포크를 사용할 수 있습니다.

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:requirements"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:requirements"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:requirements"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:requirements"

## Python으로 설치하기 {#set-up-using-python}

### 새 Python 환경 만들기 {#create-a-new-python-environment}

--8<-- "docs/getting_started/installation/python_env_setup.inc.md"

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:set-up-using-python"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:set-up-using-python"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:set-up-using-python"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:set-up-using-python"

### 미리 빌드한 wheel 설치하기 {#pre-built-wheels}

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:pre-built-wheels"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:pre-built-wheels"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:pre-built-wheels"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:pre-built-wheels"

### 소스에서 wheel 빌드하기 {#build-wheel-from-source}

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:build-wheel-from-source"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:build-wheel-from-source"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:build-wheel-from-source"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:build-wheel-from-source"

## Docker로 설치하기 {#set-up-using-docker}

### 미리 빌드한 이미지 사용하기 {#pre-built-images}

--8<-- [start:pre-built-images]

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:pre-built-images"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:pre-built-images"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:pre-built-images"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:pre-built-images"

--8<-- [end:pre-built-images]

### 소스에서 이미지 빌드하기 {#build-image-from-source}

--8<-- [start:build-image-from-source]

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:build-image-from-source"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:build-image-from-source"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:build-image-from-source"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:build-image-from-source"

--8<-- [end:build-image-from-source]

## 지원 기능 {#supported-features}

=== "NVIDIA CUDA"

    --8<-- "docs/getting_started/installation/gpu.cuda.inc.md:supported-features"

=== "AMD ROCm"

    --8<-- "docs/getting_started/installation/gpu.rocm.inc.md:supported-features"

=== "Intel XPU"

    --8<-- "docs/getting_started/installation/gpu.xpu.inc.md:supported-features"

=== "Apple Silicon"

    --8<-- "docs/getting_started/installation/gpu.apple.inc.md:supported-features"

<!-- upstream-blob: fc8d9148c56b8f07f90bb4ce96771d4448388372 -->
