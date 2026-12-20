# 설치 {#installation}

사용할 하드웨어에 맞는 설치 가이드를 선택하세요.

- [GPU](gpu.md)
    - [NVIDIA CUDA](gpu.md)
    - [AMD ROCm](gpu.md)
    - [Intel XPU](gpu.md)
    - [Apple Silicon](gpu.md) ([vLLM-Metal](https://github.com/vllm-project/vllm-metal) 사용)
- [CPU](cpu.md)
    - [Intel/AMD x86](cpu.md#intelamd-x86)
    - [ARM AArch64](cpu.md#arm-aarch64)
    - [Apple Silicon](cpu.md#apple-silicon)
    - [IBM Z (S390X)](cpu.md#ibm-z-s390x)

## 하드웨어 플러그인 {#hardware-plugins}

vLLM은 기본 `vllm` 저장소 **외부**에서 개발하는 타사 하드웨어 플러그인도 지원합니다. 이 플러그인들은 [하드웨어 플러그인 설계 제안서(RFC)](../../design/plugin_system.md)를 따릅니다.

지원하는 하드웨어의 전체 목록은 vLLM 웹사이트의 [하드웨어 호환성](https://vllm.ai/#compatibility)에서 확인할 수 있습니다.

새 하드웨어 지원을 추가하려면 [Slack](https://slack.vllm.ai/)이나 [이메일](mailto:collaboration@vllm.ai)로 vLLM 개발팀에 문의하세요.

<!-- upstream-blob: a0eb5630205699aff01a7bd4e5c6194675389d79 -->
