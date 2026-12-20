<!-- markdownlint-disable MD041 -->
--8<-- [start:installation]

Apple Silicon에서 GPU 가속 추론을 실행하려면 커뮤니티가 관리하는 하드웨어 플러그인인 [vLLM-Metal](https://github.com/vllm-project/vllm-metal)을 사용하세요. MLX를 연산 백엔드로 사용하고 Apple의 Metal 프레임워크를 통해 GPU를 직접 활용합니다.

vLLM-Metal은 Hugging Face의 [mlx-community](https://huggingface.co/mlx-community)에서 제공하는 MLX 최적화 모델과 함께 동작합니다. 이 커뮤니티는 널리 쓰이는 모델을 Apple Silicon에 맞게 최적화하고 양자화한 버전을 제공합니다.

!!! tip "팁"
    설치 및 사용 방법은 아래의 [vLLM-Metal로 설치하기](#set-up-using-vllm-metal)를 참고하세요.

--8<-- [end:installation]
--8<-- [start:requirements]

- macOS Sonoma 이상이 필요합니다.
- Apple Silicon을 탑재한 기기를 사용하세요.
- Metal 지원을 활성화해야 합니다.

!!! note "참고"
    설치 방법은 아래의 [vLLM-Metal로 설치하기](#set-up-using-vllm-metal)를 참고하세요.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

## vLLM-Metal로 설치하기 {#set-up-using-vllm-metal}

vLLM-Metal은 Apple Silicon에서 GPU를 직접 활용할 수 있도록 별도 패키지로 배포됩니다.

[vLLM-Metal 문서](https://github.com/vllm-project/vllm-metal#installation)의 설치 안내를 따르세요.

설치 과정에서 다음 작업을 수행합니다.

1. 적절한 Python 환경을 설정합니다.
2. MLX와 필요한 의존성을 설치합니다.
3. vLLM-Metal 패키지를 설치합니다.

설치가 끝나면 Metal GPU 가속을 사용해 vLLM을 실행할 수 있습니다.

!!! tip "팁"
    vLLM-Metal에서 최상의 성능을 얻으려면 Hugging Face의 [mlx-community](https://huggingface.co/mlx-community)에서 모델을 선택하세요. 이 모델들은 MLX에 최적화돼 있으며, Apple Silicon에서 효율적으로 실행되는 양자화 버전(4비트, 8비트)도 많이 제공됩니다.

    예를 들어 `mlx-community/Qwen2.5-0.5B-Instruct-4bit`를 사용할 수 있습니다.

### vLLM-Metal 사용하기 {#using-vllm-metal}

vLLM-Metal을 설치하면 명령줄 도구(CLI)로 OpenAI 호환 API 서버를 쉽게 실행할 수 있습니다.

```bash
# Activate the vLLM-Metal environment
source ~/.venv-vllm-metal/bin/activate

# Start the API server (specify your mlx-community model or it will use default)
vllm serve
```

아래와 같이 애플리케이션 시작이 완료됐다는 메시지가 나타날 때까지 2~3분 기다리세요.
> INFO:     Application startup complete.

서버가 실행되면 다음 방법 중 하나로 서버와 통신할 수 있습니다.

#### 방법 1. 대화형 채팅 {#option-1-interactive-chat}

새 터미널을 열고 대화형 채팅 세션을 시작하세요.

```bash
source ~/.venv-vllm-metal/bin/activate
vllm chat
```

#### 방법 2. curl로 API 요청 보내기 {#option-2-api-requests-with-curl}

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 50
  }'
```

#### 방법 3. Python에서 OpenAI SDK 사용하기 {#option-3-python-with-openai-sdk}

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy"  # No auth required for local server
)

response = client.chat.completions.create(
    model="mlx-community/Qwen2.5-0.5B-Instruct-4bit",
    messages=[{"role": "user", "content": "Hello!"}]
)

print(response.choices[0].message.content)
```

`vllm` CLI 명령에 관한 자세한 내용은 [OpenAI 호환 서버 문서](../../serving/online_serving/openai_compatible_server.md)를 참고하세요.

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

vLLM-Metal은 전용 패키지로 설치합니다. 위의 [vLLM-Metal로 설치하기](#set-up-using-vllm-metal)를 참고하세요.

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

소스에서 빌드하는 방법은 [vLLM-Metal 문서](https://github.com/vllm-project/vllm-metal#installation)를 참고하세요.

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

--8<-- [end:build-image-from-source]
--8<-- [start:supported-features]

vLLM-Metal은 다음 기능을 제공합니다.

- Metal을 이용한 GPU 가속
- Apple Silicon에 최적화된 MLX 기반 연산 백엔드
- OpenAI 호환 API 서버
- 널리 쓰이는 모델 아키텍처 지원

세부 기능의 지원 여부와 제약 사항은 [vLLM-Metal 문서](https://github.com/vllm-project/vllm-metal)를 참고하세요.

--8<-- [end:supported-features]

<!-- upstream-blob: 97228132e33d45bd17dde8447e03d86f5f31a548 -->
