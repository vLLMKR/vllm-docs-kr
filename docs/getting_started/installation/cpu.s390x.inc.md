<!-- markdownlint-disable MD041 -->
--8<-- [start:installation]

vLLM은 IBM Z 플랫폼의 s390x 아키텍처를 실험적으로 지원합니다. 현재 IBM Z에서 직접 실행하려면 소스에서 빌드해야 합니다.

s390x용 CPU 구현은 FP32, BF16, FP16과 AWQ 및 GPTQ 4비트 양자화, compressed-tensors INT8 W8A8을 지원합니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- 운영체제는 `Linux`입니다.
- SDK는 명령줄 도구를 포함한 `gcc/g++ >= 14.0.0`이 필요합니다.
- 명령어 집합 아키텍처(ISA)가 VXE를 지원해야 합니다. Z15 이상에서 동작합니다.
- s390x용 wheel이 없어 소스에서 빌드해야 하는 Python 패키지는 `torchvision`, `llvmlite`, `numba`, `opencv-python-headless`, `hf-xet`, `torchcodec`입니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

현재 IBM Z CPU용으로 미리 빌드한 wheel은 없습니다.

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

vLLM을 빌드하기 전에 패키지 관리자로 다음 패키지를 설치하세요. 아래는 RHEL 9.6에서 실행하는 예입니다.

```bash
dnf install -y \
    which procps findutils tar vim git patch xz ninja-build \
    gcc-toolset-14 gcc-toolset-14-binutils gcc-toolset-14-libatomic-devel zlib-devel \
    libjpeg-turbo-devel libtiff-devel libpng-devel libwebp-devel freetype-devel harfbuzz-devel \
    openssl-devel openblas openblas-devel autoconf automake libtool cmake numpy libsndfile \
    clang llvm-devel llvm-static clang-devel
```

소스에서 `numactl`을 빌드하고 설치하세요.

```bash
curl -LO https://github.com/numactl/numactl/archive/refs/tags/v2.0.19.tar.gz
tar -xvzf v2.0.19.tar.gz
cd numactl-2.0.19
./autogen.sh && ./configure && make && make install
cd ..
```

Python 패키지 `outlines-core`, `uvloop`, `hf-xet`을 설치하는 데 필요한 Rust 1.80 이상을 설치하세요.

```bash
curl https://sh.rustup.rs -sSf | sh -s -- -y && \
    . "$HOME/.cargo/env"
```

다음 명령으로 소스에서 vLLM을 빌드하고 설치하세요.

!!! tip "팁"
    `torchvision`, `llvmlite`, `numba`, `opencv-python-headless`, `hf-xet`, `torchcodec`은 s390x용 wheel이 없습니다. vLLM을 빌드하기 전에 소스에서 이 패키지들을 빌드하세요.
    `torchcodec`에는 `Dockerfile.s390x`에서 빌드하는 FFmpeg 공유 라이브러리도 필요합니다. 동영상 디코딩만 지원하며 s390x에서는 NVDEC를 사용할 수 없습니다.
    다단계 빌드의 각 단계에서 사용하는 정확한 버전과 명령은 `docker/Dockerfile.s390x`를 참고하세요.

!!! note "llvmlite에는 LLVM 20이 필요합니다"
    `llvmlite v0.47`에는 LLVM 20이 필요합니다. UBI 9.6 저장소에서 제공하는 LLVM 21과는 호환되지 않습니다.
    `llvmlite`를 빌드하기 전에 소스에서 LLVM 20을 빌드하세요.

    ```bash
    curl -LO https://github.com/llvm/llvm-project/releases/download/llvmorg-20.1.8/llvm-project-20.1.8.src.tar.xz
    tar -xf llvm-project-20.1.8.src.tar.xz
    cmake -G Ninja -S llvm-project-20.1.8.src/llvm -B llvm-build \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_INSTALL_PREFIX=/opt/llvm20 \
        -DLLVM_TARGETS_TO_BUILD="SystemZ" \
        -DLLVM_ENABLE_RTTI=ON \
        -DLLVM_BUILD_TOOLS=OFF \
        -DLLVM_BUILD_UTILS=ON \
        -DLLVM_BUILD_EXAMPLES=OFF \
        -DLLVM_BUILD_TESTS=OFF \
        -DLLVM_INCLUDE_TESTS=OFF \
        -DLLVM_INCLUDE_EXAMPLES=OFF \
        -DLLVM_INCLUDE_BENCHMARKS=OFF
    ninja -C llvm-build install
    ```

    그런 다음 LLVM 20 경로를 지정해 `llvmlite`를 빌드하세요.

    ```bash
    CMAKE_PREFIX_PATH=/opt/llvm20 LLVM_CONFIG=/opt/llvm20/bin/llvm-config \
        python setup.py bdist_wheel
    ```

```bash
uv pip install -v \
    /path/to/torchvision.whl \
    /path/to/llvmlite.whl \
    /path/to/numba.whl \
    /path/to/opencv_python_headless.whl \
    /path/to/hf_xet.whl \
    /path/to/torchcodec.whl \
    -r requirements/build/cpu.txt \
    -r requirements/cpu.txt \
    --torch-backend cpu \
    --index-strategy unsafe-best-match && \
VLLM_TARGET_DEVICE=cpu VLLM_CPU_MOE_PREPACK=0 python setup.py bdist_wheel && \
    uv pip install dist/*.whl
```

??? console "pip"
    ```bash
    pip install -v \
        --extra-index-url https://download.pytorch.org/whl/cpu \
        /path/to/torchvision.whl \
        /path/to/llvmlite.whl \
        /path/to/numba.whl \
        /path/to/opencv_python_headless.whl \
        /path/to/hf_xet.whl \
        /path/to/torchcodec.whl \
        -r requirements/build/cpu.txt \
        -r requirements/cpu.txt && \
    VLLM_TARGET_DEVICE=cpu VLLM_CPU_MOE_PREPACK=0 python setup.py bdist_wheel && \
        pip install dist/*.whl
    ```

!!! warning "TCMalloc을 사용하려면 `LD_PRELOAD`를 설정하세요"
    메모리 할당 성능을 최대한 높이려면
    [gperftools](https://github.com/gperftools/gperftools)(TCMalloc)를 소스에서 빌드해 설치한 뒤
    `LD_PRELOAD`에 추가하세요.

    ```bash
    # Build and install TCMalloc from source
    curl -LO https://github.com/gperftools/gperftools/releases/download/gperftools-2.16/gperftools-2.16.tar.gz
    tar -xzf gperftools-2.16.tar.gz
    cd gperftools-2.16
    ./configure --enable-minimal && make -j$(nproc) && sudo make install
    sudo ldconfig
    cd ..

    # Add to LD_PRELOAD
    export LD_PRELOAD="/usr/local/lib/libtcmalloc_minimal.so.4:$LD_PRELOAD"
    ```

    Docker 이미지(`Dockerfile.s390x`)에는 TCMalloc이 이미 포함돼 있으며
    `LD_PRELOAD`도 자동으로 설정됩니다.

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

현재 IBM Z CPU용으로 미리 빌드한 이미지는 없습니다.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

```bash
docker build -f docker/Dockerfile.s390x \
    --tag vllm-cpu-env .

# Launch OpenAI server
docker run --rm \
    --security-opt seccomp=unconfined \
    --cap-add SYS_NICE \
    --shm-size 4g \
    -p 8000:8000 \
    -e VLLM_CPU_KVCACHE_SPACE=<KV cache space> \
    -e VLLM_CPU_OMP_THREADS_BIND=<CPU cores for inference> \
    vllm-cpu-env \
    --model meta-llama/Llama-3.2-1B-Instruct \
    --dtype bfloat16 \
    other vLLM OpenAI server arguments
```

!!! tip "팁"
    `--privileged=true`로 실행해도 되지만 더 많은 권한을 부여하므로 일반적으로 권장하지 않습니다.

--8<-- [end:build-image-from-source]
--8<-- [start:extra-information]
--8<-- [end:extra-information]

<!-- upstream-blob: 4f2c052fac45117d684fbb35ca2256c55cf16897 -->
