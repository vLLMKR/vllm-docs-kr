# 빠른 시작 {#quickstart}

<!-- upstream-blob: 879035604462d13be94f7795357bdd701298726d -->

이 가이드에서는 vLLM을 설치한 다음 두 가지 방식으로 모델을 실행합니다.

- [오프라인 배치 추론](#offline-batched-inference)
- [온라인 서빙](#online-serving)

## 사전 준비 {#prerequisites}

- 운영체제는 Linux를 사용합니다.
- Python 3.11~3.14가 필요합니다.

!!! note "참고"
    macOS에서도 [vLLM-Metal](https://github.com/vllm-project/vllm-metal)을 사용하면 Apple Silicon의 GPU로 추론할 수 있습니다. [GPU 설치 가이드](installation/gpu.md)에서 ‘Apple Silicon’ 탭을 선택하세요.

## 설치 {#installation}

=== "NVIDIA CUDA"

    NVIDIA GPU를 사용한다면 [pip](https://pypi.org/project/vllm/)로 vLLM을 바로 설치할 수 있습니다.

    Python 환경을 빠르게 만들고 관리하려면 [uv](https://docs.astral.sh/uv/)를 권장합니다. [설치 안내](https://docs.astral.sh/uv/#getting-started)에 따라 `uv`를 설치한 뒤 다음 명령으로 새 환경을 만들고 vLLM을 설치하세요.

    ```bash
    uv venv --python 3.14 --seed
    source .venv/bin/activate
    uv pip install vllm --torch-backend=auto
    vllm download-kernels
    ```

    `vllm download-kernels`는 미리 컴파일된 커널을 설치합니다. 이 단계를 건너뛰면 vLLM이 시작할 때 커널을 내려받아 컴파일하므로 Ampere 이후 세대의 GPU에서는 몇 분이 더 걸릴 수 있습니다. 자세한 내용은 [설치 가이드](installation/gpu.md)를 참고하세요.

    `--torch-backend=auto` 옵션을 지정하거나 `UV_TORCH_BACKEND=auto`를 설정하면 `uv`가 설치된 CUDA 드라이버 버전을 확인해 [적합한 PyTorch 패키지 인덱스를 자동으로 선택합니다](https://docs.astral.sh/uv/guides/integration/pytorch/#automatic-backend-selection). 특정 백엔드(예를 들어 `cu126`)를 사용하려면 `--torch-backend=cu126` 또는 `UV_TORCH_BACKEND=cu126`을 지정하세요.

    환경을 따로 유지하지 않고 `vllm serve` 같은 명령을 실행하려면 `uv run`에 `--with [의존성]` 옵션을 추가하세요.

    ```bash
    uv run --with vllm vllm --help
    ```

    [conda](https://docs.conda.io/projects/conda/en/latest/user-guide/getting-started.html)로 Python 환경을 관리할 수도 있습니다. 이 환경 안에서 `uv`를 관리하려면 `pip`로 설치하세요.

    ```bash
    conda create -n myenv python=3.14 -y
    conda activate myenv
    pip install --upgrade uv
    uv pip install vllm --torch-backend=auto
    ```

=== "AMD ROCm"

    AMD GPU에서는 `uv`로 vLLM을 설치할 수 있습니다.

    [uv](https://docs.astral.sh/uv/)는 Python 환경을 빠르게 관리하고 [기본 인덱스보다 추가 인덱스를 우선합니다](https://docs.astral.sh/uv/pip/compatibility/#packages-that-exist-on-multiple-indexes). 이런 이유로 AMD GPU에서도 `uv`를 권장합니다. [설치 안내](https://docs.astral.sh/uv/#getting-started)에 따라 `uv`를 설치한 다음 새 환경을 만들고 vLLM을 설치하세요.

    ```bash
    uv venv --python 3.14 --seed
    source .venv/bin/activate
    uv pip install vllm --extra-index-url https://wheels.vllm.ai/rocm/
    ```

    !!! note "참고"
        현재 Python 3.14, ROCm 7.0, `glibc >= 2.35`를 지원합니다.

    !!! note "참고"
        기존에는 AMD의 Docker 릴리스 파이프라인을 통해 `rocm/vllm-dev`에 이미지를 배포했습니다. 이 방식은 단계적으로 종료하고 vLLM의 Docker 릴리스 파이프라인으로 전환하고 있습니다.

    !!! tip "팁"
        최신 개발 버전을 테스트하려면 [vllm/vllm-openai-rocm:nightly](https://hub.docker.com/r/vllm/vllm-openai-rocm/tags) Docker 이미지를 사용할 수 있습니다.

=== "Intel GPU"

    vLLM은 XPU 백엔드를 통해 Intel GPU를 지원합니다. 사전 빌드된 XPU용 wheel도 제공할 예정입니다.

    v0.26.0부터 vLLM 릴리스에 Intel GPU용 Docker 이미지가 포함됩니다. [vllm/vllm-openai-xpu:nightly](https://hub.docker.com/r/vllm/vllm-openai-xpu/tags) 이미지로 개발 버전도 사용할 수 있습니다.

    !!! tip "팁"
        소스에서 빌드하거나 Docker 이미지를 설정하는 방법은 [GPU 설치 가이드](installation/gpu.md)의 ‘Intel XPU’ 탭에서 확인하세요.

=== "Google TPU"

    Google TPU에서 vLLM을 실행하려면 `vllm-tpu` 패키지를 설치하세요.

    ```bash
    uv pip install vllm-tpu
    ```

    !!! note "참고"
        Docker 사용법, 소스 빌드, 문제 해결 방법은 [vLLM TPU 문서](https://docs.vllm.ai/projects/tpu/en/latest/)를 참고하세요.

=== "Ascend NPU"

    Ascend NPU에서는 커뮤니티가 관리하는 하드웨어 플러그인인 [vLLM Ascend](https://github.com/vllm-project/vllm-ascend)를 사용해 vLLM을 실행할 수 있습니다.

    [vLLM Ascend 빠른 시작](https://docs.vllm.ai/projects/ascend/en/latest/quick_start.html)에 따라 설치하세요.

    !!! note "참고"
        Ascend 설정은 NPU 하드웨어와 CANN 버전에 따라 다릅니다. 지원 버전과 Docker 사용법, 문제 해결 방법은 [vLLM Ascend 문서](https://docs.vllm.ai/projects/ascend/en/latest/)를 참고하세요.

=== "Apple Silicon (Mac)"

    Apple Silicon Mac에서는 vLLM-Metal을 사용해 Apple의 Metal 프레임워크로 GPU 가속 추론을 실행할 수 있습니다.

    [vLLM-Metal 설치 문서](https://github.com/vllm-project/vllm-metal#installation)를 따라 설치하세요.

    !!! note "참고"
        vLLM-Metal은 연산 백엔드로 MLX를 사용합니다. Hugging Face의 [mlx-community](https://huggingface.co/mlx-community)에서 MLX에 최적화된 모델을 선택하세요.

    !!! tip "팁"
        자세한 내용은 [GPU 설치 가이드](installation/gpu.md)의 ‘Apple Silicon’ 탭에서 확인하세요.

!!! note "참고"
    CUDA 이외의 플랫폼을 비롯한 환경별 설치 방법은 [설치 가이드](installation/README.md)를 참고하세요.

## 오프라인 배치 추론 {#offline-batched-inference}

vLLM을 설치했다면 여러 프롬프트를 목록으로 전달해 텍스트를 생성할 수 있습니다. 이를 오프라인 배치 추론이라고 합니다. 전체 예제는 [examples/basic/offline_inference/basic.py](../../examples/basic/offline_inference/basic.py)에서 확인하세요.

먼저 [LLM][vllm.LLM]과 [SamplingParams][vllm.SamplingParams] 클래스를 가져옵니다.

- [LLM][vllm.LLM]은 vLLM 엔진으로 오프라인 추론을 실행하는 핵심 클래스입니다.
- [SamplingParams][vllm.SamplingParams]로 샘플링에 사용할 매개변수를 지정합니다.

```python
from vllm import LLM, SamplingParams
```

다음으로 입력 프롬프트 목록과 텍스트 생성에 사용할 샘플링 매개변수를 정의합니다. 여기서는 [샘플링 온도](https://arxiv.org/html/2402.05201v1)를 `0.8`로, [핵 샘플링 확률](https://en.wikipedia.org/wiki/Top-p_sampling)을 `0.95`로 설정합니다. 자세한 내용은 [추론 매개변수](../api/README.md#inference-parameters)를 참고하세요.

!!! important "중요"
    Hugging Face 모델 저장소에 `generation_config.json`이 있으면 vLLM은 기본적으로 이 파일을 읽어 모델 제작자가 권장하는 샘플링 매개변수를 적용합니다. 대부분의 경우 [SamplingParams][vllm.SamplingParams]를 별도로 지정하지 않아도 이 설정으로 좋은 결과를 얻을 수 있습니다.

    vLLM 자체의 기본 샘플링 매개변수를 사용하려면 [LLM][vllm.LLM] 인스턴스를 만들 때 `generation_config="vllm"`을 지정하세요.

```python
prompts = [
    "Hello, my name is",
    "The president of the United States is",
    "The capital of France is",
    "The future of AI is",
]
sampling_params = SamplingParams(temperature=0.8, top_p=0.95)
```

[LLM][vllm.LLM] 클래스로 오프라인 추론에 사용할 vLLM 엔진과 [OPT-125M 모델](https://arxiv.org/abs/2205.01068)을 초기화합니다. 다른 모델을 사용하려면 [지원 모델 목록](../models/supported_models.md)을 확인하세요.

```python
llm = LLM(model="facebook/opt-125m")
```

!!! note "참고"
    vLLM은 기본적으로 [Hugging Face](https://huggingface.co/)에서 모델을 내려받습니다. [ModelScope](https://www.modelscope.cn)를 사용하려면 엔진을 초기화하기 전에 `VLLM_USE_MODELSCOPE` 환경 변수를 설정하세요.

    ```shell
    export VLLM_USE_MODELSCOPE=True
    ```

이제 `llm.generate`를 호출합니다. 이 메서드는 프롬프트를 엔진의 대기열에 넣고 한꺼번에 처리해 높은 처리량으로 텍스트를 생성합니다. 반환값은 `RequestOutput` 객체의 목록이며, 각 객체에 해당 요청의 출력 토큰이 모두 들어 있습니다.

```python
outputs = llm.generate(prompts, sampling_params)

for output in outputs:
    prompt = output.prompt
    generated_text = output.outputs[0].text
    print(f"Prompt: {prompt!r}, Generated text: {generated_text!r}")
```

!!! note "참고"
    `llm.generate`는 입력 프롬프트에 모델의 채팅 템플릿을 자동으로 적용하지 않습니다. 지시 튜닝 모델이나 채팅 모델을 사용할 때는 해당 모델의 채팅 템플릿을 직접 적용하세요. 또는 OpenAI의 `client.chat.completions`에 전달하는 형식과 같은 메시지 목록을 `llm.chat`에 넘겨도 됩니다.

    ??? code "예제 코드"

        ```python
        # Using tokenizer to apply chat template
        from transformers import AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained("/path/to/chat_model")
        messages_list = [
            [{"role": "user", "content": prompt}]
            for prompt in prompts
        ]
        texts = tokenizer.apply_chat_template(
            messages_list,
            tokenize=False,
            add_generation_prompt=True,
        )

        # Generate outputs
        outputs = llm.generate(texts, sampling_params)

        # Print the outputs.
        for output in outputs:
            prompt = output.prompt
            generated_text = output.outputs[0].text
            print(f"Prompt: {prompt!r}, Generated text: {generated_text!r}")

        # Using chat interface.
        outputs = llm.chat(messages_list, sampling_params)
        for idx, output in enumerate(outputs):
            prompt = prompts[idx]
            generated_text = output.outputs[0].text
            print(f"Prompt: {prompt!r}, Generated text: {generated_text!r}")
        ```

## 온라인 서빙 {#online-serving}

vLLM을 OpenAI API 프로토콜을 구현한 서버로 배포하면 OpenAI API를 이용하던 애플리케이션에서 호출 방식을 유지한 채 vLLM으로 전환할 수 있습니다.

기본 서버 주소는 `http://localhost:8000`입니다. `--host`와 `--port` 인수로 주소와 포트를 바꿀 수 있습니다. 서버는 현재 한 번에 모델 하나를 제공하며 [모델 목록 조회](https://platform.openai.com/docs/api-reference/models/list), [채팅 완성 생성](https://platform.openai.com/docs/api-reference/chat/completions/create), [텍스트 완성 생성](https://platform.openai.com/docs/api-reference/completions/create) 등의 엔드포인트를 지원합니다.

다음 명령으로 [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) 모델을 사용하는 vLLM 서버를 시작하세요.

```bash
vllm serve Qwen/Qwen2.5-1.5B-Instruct
```

!!! note "참고"
    서버는 기본적으로 토크나이저에 저장된 채팅 템플릿을 사용합니다.
    [채팅 템플릿 설정](../serving/online_serving/README.md#chat-template)에서 다른 템플릿을 지정하는 방법을 확인할 수 있습니다.
!!! important "중요"
    서버는 기본적으로 Hugging Face 모델 저장소에 `generation_config.json`이 있으면 이 파일의 설정을 적용합니다. 이에 따라 일부 샘플링 매개변수의 기본값이 모델 제작자의 권장값으로 바뀔 수 있습니다.

    이 동작을 끄려면 서버를 시작할 때 `--generation-config vllm`을 지정하세요.

OpenAI API와 같은 형식으로 서버에 요청을 보낼 수 있습니다. 다음 명령으로 모델 목록을 조회해 보세요.

```bash
curl http://localhost:8000/v1/models
```

서버가 요청 헤더의 API 키를 검사하도록 하려면 `--api-key` 인수나 `VLLM_API_KEY` 환경 변수를 설정하세요.
`--api-key` 뒤에 키를 여러 개 지정하면 서버는 그중 어느 키로 보낸 요청이든 허용합니다. 키를 교체할 때 유용합니다.

### vLLM에서 OpenAI Completions API 사용하기 {#openai-completions-api-with-vllm}

서버가 시작되면 다음과 같이 모델에 프롬프트를 보낼 수 있습니다.

```bash
curl http://localhost:8000/v1/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "Qwen/Qwen2.5-1.5B-Instruct",
        "prompt": "San Francisco is a",
        "max_tokens": 7,
        "temperature": 0
    }'
```

서버가 OpenAI API와 호환되므로 기존 애플리케이션에서 쓰던 `openai` Python 패키지로도 요청을 보낼 수 있습니다.

??? code "예제 코드"

    ```python
    from openai import OpenAI

    # Modify OpenAI's API key and API base to use vLLM's API server.
    openai_api_key = "EMPTY"
    openai_api_base = "http://localhost:8000/v1"
    client = OpenAI(
        api_key=openai_api_key,
        base_url=openai_api_base,
    )
    completion = client.completions.create(
        model="Qwen/Qwen2.5-1.5B-Instruct",
        prompt="San Francisco is a",
    )
    print("Completion result:", completion)
    ```

더 자세한 예제는 [examples/basic/offline_inference/basic.py](../../examples/basic/offline_inference/basic.py)를 참고하세요.

### vLLM에서 OpenAI Chat Completions API 사용하기 {#openai-chat-completions-api-with-vllm}

vLLM은 OpenAI Chat Completions API도 지원합니다. 채팅 인터페이스를 사용하면 모델과 주고받은 메시지를 대화 기록으로 저장하고 후속 요청에 포함할 수 있습니다. 이전 맥락을 이어 가거나 더 자세한 설명을 요청할 때 유용합니다.

[채팅 완성 생성](https://platform.openai.com/docs/api-reference/chat/completions/create) 엔드포인트로 모델에 메시지를 보내 보세요.

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "Qwen/Qwen2.5-1.5B-Instruct",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Who won the world series in 2020?"}
        ]
    }'
```

`openai` Python 패키지로도 같은 방식으로 요청할 수 있습니다.

??? code "예제 코드"

    ```python
    from openai import OpenAI
    # Set OpenAI's API key and API base to use vLLM's API server.
    openai_api_key = "EMPTY"
    openai_api_base = "http://localhost:8000/v1"

    client = OpenAI(
        api_key=openai_api_key,
        base_url=openai_api_base,
    )

    chat_response = client.chat.completions.create(
        model="Qwen/Qwen2.5-1.5B-Instruct",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Tell me a joke."},
        ],
    )
    print("Chat response:", chat_response)
    ```

## 어텐션 백엔드 {#on-attention-backends}

vLLM은 다양한 플랫폼과 가속기 아키텍처에서 어텐션을 효율적으로 계산할 수 있도록 여러 백엔드를 지원합니다. 시스템과 모델 사양에 맞는 백엔드 중 성능이 가장 좋은 것을 자동으로 선택합니다.

직접 선택하려면 명령줄에서 `--attention-backend` 인수를 지정하세요.

```bash
# For online serving
vllm serve Qwen/Qwen2.5-1.5B-Instruct --attention-backend FLASH_ATTN

# For offline inference
python script.py --attention-backend FLASHINFER
```

플랫폼별로 선택할 수 있는 백엔드의 예는 다음과 같습니다.

- NVIDIA CUDA — `FLASH_ATTN` 또는 `FLASHINFER`
- AMD ROCm — `TRITON_ATTN`, `ROCM_ATTN`, `ROCM_RDNA_ATTN` (gfx1150..gfx1153, RDNA4), `ROCM_AITER_FA`, `ROCM_AITER_UNIFIED_ATTN`, `TRITON_MLA`, `ROCM_AITER_MLA` 또는 `ROCM_AITER_TRITON_MLA`
- Intel XPU — `FLASH_ATTN`, `TRITON_ATTN`, `XPU_ATTN`, `TRITON_MLA`, `XPU_MLA_SPARSE`, `TORCH_SDPA` 또는 `TURBOQUANT`

!!! tip "팁"
    FlashInfer는 vLLM과 함께 설치되지만 미리 컴파일된 커널은 별도로 설치해야 합니다. vLLM을 설치하거나 업그레이드한 후 `vllm download-kernels`를 실행해 두면 시작할 때 커널을 내려받아 컴파일하는 과정을 생략할 수 있습니다.
