<!-- markdownlint-disable MD041 -->
--8<-- [start:installation]

vLLM은 Apple Silicon을 탑재한 macOS 환경을 실험적으로 지원합니다. 현재 macOS에서 직접 실행하려면 소스에서 빌드해야 합니다.

macOS용 CPU 구현은 현재 FP32와 FP16 자료형을 지원합니다.

!!! tip "vLLM-Metal로 GPU 가속 추론 실행하기"
    Apple Silicon에서 Metal로 GPU 가속 추론을 실행하려면 [vllm-metal](https://github.com/vllm-project/vllm-metal)을 참고하세요. 커뮤니티가 관리하는 이 하드웨어 플러그인은 MLX를 연산 백엔드로 사용합니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- 운영체제는 `macOS Sonoma` 이상이어야 합니다.
- SDK는 명령줄 도구를 포함한 `Xcode 15.4` 이상이 필요합니다.
- 컴파일러는 `Apple Clang >= 15.0.0`을 사용하세요.

!!! note "참고"
    CI에서는 정식 출시된 최신 Apple Silicon 러너에서 macOS용 CPU 빌드의 기본 동작을 확인합니다.
    다른 macOS 또는 Apple Clang 버전은 가능한 범위에서 지원합니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

현재 Apple Silicon CPU용으로 미리 빌드한 wheel은 없습니다.

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

Xcode와 Apple Clang이 포함된 명령줄 도구를 설치한 다음, 아래 명령으로 소스에서 vLLM을 빌드하고 설치하세요.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
uv pip install -r requirements/cpu.txt
uv pip install -e .
```

!!! note "참고"
    macOS에서는 `VLLM_TARGET_DEVICE`가 자동으로 `cpu`로 설정됩니다. 현재 이 빌드에서 지원하는 장치는 CPU뿐입니다.

!!! example "문제 해결"
    다음과 같이 표준 C++ 헤더를 찾을 수 없어 빌드에 실패하면
    [Xcode용 명령줄 도구](https://developer.apple.com/download/all/)를 제거한 뒤 다시 설치해 보세요.

    ```text
    [...] fatal error: 'map' file not found
            1 | #include <map>
                |          ^~~~~
        1 error generated.
        [2/8] Building CXX object CMakeFiles/_C.dir/csrc/cpu/pos_encoding.cpp.o

    [...] fatal error: 'cstddef' file not found
            10 | #include <cstddef>
                |          ^~~~~~~~~
        1 error generated.
    ```

    ---

    다음과 같은 C++11/C++17 호환성 오류로 빌드가 실패한다면 빌드 시스템이 이전 C++ 표준을 기본값으로 사용하고 있기 때문입니다.

    ```text
    [...] error: 'constexpr' is not a type
    [...] error: expected ';' before 'constexpr'
    [...] error: 'constexpr' does not name a type
    ```

    **해결 방법**은 컴파일러가 사용할 표준을 명시하는 것입니다. `cmake/cpu_extension.cmake`에서 `set(CMAKE_CXX_STANDARD_REQUIRED ON)` 앞에 `set(CMAKE_CXX_STANDARD 17)`을 추가하세요.

    다음 명령으로 컴파일러가 지원하는 C++ 표준을 확인할 수 있습니다.
    ```bash
    clang++ -std=c++17 -pedantic -dM -E -x c++ /dev/null | grep __cplusplus
    ```
    Apple Clang 16에서는 `#define __cplusplus 201703L`이 표시돼야 합니다.

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

현재 Arm 기반 CPU용으로 미리 빌드한 이미지는 없습니다.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

--8<-- [end:build-image-from-source]
--8<-- [start:extra-information]
--8<-- [end:extra-information]

<!-- upstream-blob: 479b6d2c011a438653fb24c8969383087bd780d6 -->
