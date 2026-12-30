# 보안 {#security}

<!-- upstream-blob: 52146df139595c6da5ea1d6c573c0d367c8510f8 -->

## 노드 간 통신 {#inter-node-communication}

여러 노드에 vLLM을 배포하면 노드 간 통신은 모두 **기본적으로 안전하지 않습니다**. 반드시 모든 노드를 격리된 네트워크에 배치해 노드 간 통신을 보호하세요. 보호 대상에는 다음과 같은 통신이 포함됩니다.

1. PyTorch 분산 통신(PyTorch Distributed)
2. 키와 값(key-value)을 저장하는 KV 캐시를 전송할 때의 통신
3. 텐서 병렬(tensor parallelism), 파이프라인 병렬(pipeline parallelism), 데이터 병렬(data parallelism) 처리에 사용하는 통신

### 노드 간 통신 설정 옵션 {#configuration-options-for-inter-node-communications}

vLLM에서 노드 간 통신에 사용할 IP 주소와 포트는 다음과 같이 설정합니다.

#### 1. **환경 변수** {#1-environment-variables}

- `VLLM_HOST_IP`로 vLLM 프로세스가 통신에 사용할 IP 주소를 지정합니다.

#### 2. **KV 캐시 전송 설정** {#2-kv-cache-transfer-configuration}

- `--kv-ip`는 KV 캐시 전송에 사용할 IP 주소입니다. 기본값은 127.0.0.1입니다.
- `--kv-port`는 KV 캐시 전송에 사용할 포트입니다. 기본값은 14579입니다.

#### 3. **데이터 병렬 처리 설정** {#3-data-parallel-configuration}

- `data_parallel_master_ip`는 데이터 병렬 처리를 조율하는 마스터의 IP 주소입니다. 기본값은 127.0.0.1입니다.
- `data_parallel_master_port`는 데이터 병렬 마스터의 포트입니다. 기본값은 29500입니다.

### PyTorch Distributed 사용 시 유의 사항 {#notes-on-pytorch-distributed}

vLLM은 일부 노드 간 통신에 PyTorch의 분산 기능을 사용합니다.
PyTorch Distributed의 보안 고려 사항은 [PyTorch 보안 가이드](https://github.com/pytorch/pytorch/security/policy#using-distributed-features)를 참고하세요.

PyTorch 보안 가이드의 주요 내용은 다음과 같습니다.

- PyTorch Distributed의 기능은 내부 통신 전용입니다.
- 신뢰할 수 없는 환경이나 네트워크에서 사용하도록 설계되지 않았습니다.
- 성능을 위해 접근 권한을 확인하는 프로토콜을 사용하지 않습니다.
- 메시지를 암호화하지 않고 전송합니다.
- 연결 요청이 어디에서 들어오든 검사 없이 허용합니다.

## 보안 권장 사항 {#security-recommendations}

### 1. **네트워크 격리** {#1-network-isolation}

- 격리된 전용 네트워크에 vLLM 노드를 배포하세요.
- 네트워크를 여러 구역으로 나눠 무단 접근을 차단하세요.
- 적절한 방화벽 규칙을 적용하세요.

### 2. **설정 권장 사항** {#2-configuration-best-practices}

- `VLLM_HOST_IP`에는 항상 사용할 IP 주소를 직접 지정하세요. 기본값을 그대로 사용하지 마세요.
- 노드 간 통신에 필요한 포트만 허용하도록 방화벽을 설정하세요.

### 3. **접근 제어** {#3-access-control}

- 배포 환경에 대한 물리적 접근과 네트워크 접근을 제한하세요.
- 관리 인터페이스에서는 사용자의 신원을 인증하고 접근 권한을 확인하세요.
- 시스템의 각 구성 요소에는 작업에 꼭 필요한 권한만 부여하세요. 이를 최소 권한 원칙이라고 합니다.

### 4. **미디어를 가져올 수 있는 도메인 제한** {#4-restrict-domains-access-for-media-urls}

서버 측 요청 위조(SSRF) 공격을 방지하려면 `--allowed-media-domains`로 vLLM이 미디어를 가져올 수 있는 도메인을 제한하세요.
예를 들어 `--allowed-media-domains upload.wikimedia.org github.com www.bogotobogo.com`과 같이 설정합니다.

이 제한은 온라인 서빙 API의 멀티모달(multimodal) 입력과 **배치 실행기**(`vllm run-batch`)에 모두 적용됩니다.
배치 실행기에서도 음성 전사나 번역을 일괄 처리할 때 요청의 `file_url` 값이 같은 허용 목록에 있는 도메인을 가리키는지 확인합니다.

도메인을 제한하지 않으면 악의적인 사용자가 다음과 같은 목적으로 URL을 제공할 수 있습니다.

- **내부 서비스 접근** — 서버가 외부에 공개할 의도가 없는 서비스에 접근하도록 유도합니다(SSRF). 내부 네트워크의 엔드포인트(endpoint)나 클라우드 메타데이터 서비스(예를 들어 `169.254.169.254`)가 여기에 해당합니다.
- **과도한 리소스 소모** — 매우 큰 파일이나 응답이 느린 엔드포인트를 가리키는 URL을 제공해 서버가 데이터를 제한 없이 다운로드하도록 유도합니다. 이로 인해 메모리, 디스크 공간 또는 네트워크 대역폭이 고갈될 수 있습니다.

미디어를 가져올 도메인만 허용 목록에 명시하면 이런 방식으로 서버를 악용할 여지를 크게 줄일 수 있습니다.

HTTP 리디렉션(redirect)을 통한 도메인 제한 우회를 막으려면 `VLLM_MEDIA_URL_ALLOW_REDIRECTS=0`으로 설정해 리디렉션을 따르지 않는 방법도 고려하세요.

### 5. **미디어 다운로드 크기와 디코딩 후 크기 제한** {#5-restrict-media-download-and-decode-sizes}

원격 서버의 미디어 응답이나 압축된 미디어 파일을 처리할 때 메모리가 수 기가바이트까지 필요할 수 있습니다.
vLLM은 메모리 부족으로 인한 서비스 거부(denial of service)를 방지하기 위해 다운로드 크기와 디코딩(decoding) 후 크기를 제한합니다.

| 환경 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `VLLM_MAX_MEDIA_DOWNLOAD_SIZE_MB` | `256` | 원격 서버에서 받는 미디어 응답 한 건의 최대 크기(MB)입니다. 응답을 스트리밍으로 받는 도중 한도를 넘으면 본문 전체를 메모리에 올리기 전에 응답을 거부합니다. |
| `VLLM_MAX_MEDIA_REQUEST_DOWNLOAD_SIZE_MB` | `256` | 요청 하나에서 HTTP로 다운로드할 수 있는 미디어의 총크기 한도입니다. 데이터를 받는 동안 바이트 수를 합산해 한도를 적용합니다. 여러 파일을 동시에 다운로드할 때나 다운로드를 다시 시도할 때 받은 데이터도 합산합니다. |
| `VLLM_MAX_IMAGE_PIXELS` | `178956970`(약 179M 픽셀) | 디코딩한 이미지의 최대 픽셀 수입니다. 한도를 넘으면 이미지 픽셀을 저장할 메모리를 할당하기 전에 거부합니다. 기본값은 PIL이 압축 해제 폭탄(decompression bomb)을 차단하는 기준과 같습니다. 압축을 풀면 크기가 급격히 커지는 이미지를 막기 위한 값으로, PIL의 기본 픽셀 수 한도의 2배입니다. RGB 이미지 기준 약 680 MB에 해당합니다. |
| `VLLM_MAX_MEDIA_REQUEST_DECODE_BYTES` | `715827880`(약 683 MiB) | 요청 하나에서 이미지, 동영상 프레임, 오디오를 디코딩한 뒤의 크기를 모두 합한 최대 바이트 수입니다. 이미지는 디코딩 전에 픽셀당 4바이트로 계산합니다. 오디오에도 디코딩 전에 한도를 적용합니다. 동영상은 프레임을 샘플링한 뒤 디코딩하기 전에 픽셀당 3바이트로 계산합니다. `video/jpeg` 프레임 시퀀스는 여러 프레임을 쌓아 만든 출력 배열도 계산에 포함합니다. 이 배열에 메모리를 할당하기 전에 각 프레임의 픽셀당 3바이트를 추가로 계산합니다. |
| `VLLM_MAX_MEDIA_PREPROCESSING_BYTES` | `715827880`(약 683 MiB) | 아래에 나열된 Python 프로세서가 프롬프트 하나를 전처리하는 데 사용할 것으로 예상되는 메모리의 상한(바이트)입니다. 요청별 디코딩 한도와 별도로 적용합니다. |
| `VLLM_MAX_AUDIO_CLIP_FILESIZE_MB` | `25` | 압축된 오디오 파일 하나의 최대 크기(MB)입니다. 디코딩을 시작하기 전에 모든 오디오 입력에 적용합니다. 여기에는 멀티모달 채팅 URL, 음성 인식용 업로드 파일, data: URL, 로컬 파일 경로가 포함됩니다. |
| `VLLM_MAX_AUDIO_DECODE_DURATION_S` | `600` | 디코딩한 오디오의 최대 재생 시간(초)입니다. 압축된 오디오를 디코딩할 때 float32 형식의 PCM 데이터가 수 기가바이트까지 커지는 것을 방지합니다. |
| `VLLM_MAX_AUDIO_DECODE_BYTES` | `268435456`(256 MiB) | 오디오를 디코딩할 때 float32 형식의 PCM 데이터에 할당할 수 있는 최대 바이트 수입니다. 헤더의 샘플링 주파수(sample rate)가 실제보다 높게 조작되면 계산한 재생 시간이 짧아져 길이 제한을 우회할 수 있습니다. 이 바이트 한도는 그 경우에도 실제 프레임 수에 따라 수 GiB의 메모리가 할당되는 것을 방지합니다. |
| `VLLM_MAX_EMBED_DECODE_BYTES` | `2147483648`(2 GiB) | 클라이언트가 보낸 임베딩 데이터(`prompt_embeds`, `image_embeds`, `audio_embeds`, `video_embeds`)를 밀집 텐서(dense tensor)로 변환할 때 할당할 수 있는 최대 바이트 수입니다. 희소 텐서(sparse tensor)는 자체적으로 전체 크기와 차원 정보(shape)를 담고 있어 수백 바이트의 데이터도 밀집 텐서로 변환하면 수백 GiB까지 커질 수 있습니다. `torch.save` 아카이브에도 텐서 데이터가 DEFLATE 방식으로 압축되어 있을 수 있습니다. vLLM은 `torch.load`를 호출하기 전에 아카이브의 압축을 풀었을 때의 크기를 확인하고, `to_dense()`를 호출하기 전에 밀집 텐서의 크기를 확인합니다. 한도를 초과하면 해당 메모리를 할당하지 않습니다. `0`으로 설정하면 이 제한이 해제됩니다. |

온라인 풀링(pooling), 점수 계산, 순위 재조정(reranking), 임베딩 요청과 배치 채팅 요청에서는 미디어 다운로드 및 디코딩에 대한 요청별 한도가 배치 전체에 적용됩니다.
동기식 HTTP 요청으로 미디어를 가져올 때 리디렉션을 따라가면 중간 응답의 본문은 읽지 않고 해당 응답을 닫습니다.

`--media-io-kwargs`를 사용하면 이미지나 오디오 등 미디어 유형(modality)별로 압축 파일의 크기 한도를 설정할 수도 있습니다.
예를 들어 이미지에는 `{"image": {"max_filesize_mb": 256}}`과 같이 지정합니다. 기본값은 `256` MiB입니다.
오디오는 `{"audio": {"max_filesize_mb": ...}}`와 같이 지정하면 이 값이 `VLLM_MAX_AUDIO_CLIP_FILESIZE_MB`보다 우선합니다.

위 설정 중 하나를 `0`으로 지정하면 해당 제한이 해제됩니다.
제한을 해제하면 리소스 고갈 공격을 막는 보호 기능이 사라집니다. 따라서 신뢰할 수 없는 사용자가 접근할 수 있는 배포 환경에서는 **제한 해제를 권장하지 않습니다**.

### 6. 미디어 전처리 한도 {#6-media-preprocessing-limit}

이 한도를 지원하는 Python 프로세서는 전처리에 필요한 메모리를 다음과 같이 계산합니다.
이미지 및 동영상 텐서를 검사할 때는 현재 요청에서 처리하는 항목만 계산에 포함합니다.
캐시된 항목은 전처리를 건너뜁니다. 따라서 캐시가 비어 있을 때는 한도를 초과해 거부된 프롬프트도 필요한 항목이 캐시에 있으면 허용될 수 있습니다.
다만 FunAudioChat은 캐시를 조회하기 전에 오디오 파형의 개수부터 제한합니다.

- FunAudioChat은 패딩(padding), 고속 푸리에 변환(FFT), 로그 멜(log-Mel) 특징 추출에 필요한 버퍼의 최대 사용량을 기준으로 처리할 수 있는 파형 수를 계산합니다.
  디코딩 후에는 각 클립의 샘플 수를 기준으로 파형 복사본에 필요한 메모리도 계산합니다. 멀티모달 항목 수에 설정한 한도는 파형과 `audio_embeds`에 모두 적용됩니다.
- Qwen2-Audio와 Qwen3-ASR은 캐시된 오디오까지 포함해 프롬프트 전체에서 특징을 추출하는 데 필요한 메모리를 추정합니다.
  이때 입력 길이를 맞추기 위한 패딩과 잘라내기 설정을 고려합니다. 기본적으로 Qwen2-Audio는 배치 전체를 설정된 최대 길이에 맞춰 패딩하고, Qwen3-ASR은 각 클립에 개별적으로 패딩을 적용합니다.
- Nano Nemotron VL은 호스트에서 이미지를 전처리하는 데 필요한 메모리를 추정합니다.
  CPU에서 이미지 크기를 조정할 때는 크기를 조정한 이미지 조각(타일), 조정 중에 생성한 임시 데이터, 타일을 이어 붙일 때 필요한 메모리를 모두 계산합니다.
  CPU에서 정규화까지 수행하면 원본 해상도의 float32 입력 버퍼 중 가장 큰 버퍼도 계산에 포함합니다.
  디바이스에서 크기를 조정할 때는 이미지를 동적으로 타일로 나누는 과정에서 업로드를 위해 준비한 원본 해상도의 `uint8` 이미지도 계산에 포함합니다.
- DeepSeek-VL2와 Molmo2는 이미지 타일과 임시 텐서를 실제로 생성하기 전에 필요한 메모리를 계산합니다.
- DeepSeek-OCR과 Unlimited-OCR은 문서 내 모든 페이지의 전체 이미지(global view)와 부분 타일(local tile)에 필요한 메모리를 합산합니다. 여기에 뷰 하나를 처리할 때 필요한 임시 버퍼도 포함합니다.
  여러 페이지로 된 긴 스캔 문서를 처리할 때는 페이지 수와 자르기 설정에 맞춰 한도를 조정하세요.
- Qwen3-VL과 LLaVA-OneVision은 각 클립을 처리하기 전에 동영상 픽셀 텐서에 필요한 바이트 수를 전처리 한도 계산에 미리 반영합니다. 처리 후에는 실제 출력 크기를 바이트 단위로 확인합니다.
  Qwen3-VL은 개별 텐서가 메모리에 남아 있는 동안 이 텐서들을 이어 붙인 출력에 필요한 메모리도 계산합니다.
  Python 프런트엔드에서 두 프로세서는 기본적으로 프롬프트당 동영상을 최대 32개까지 허용합니다.
  이 기본값은 Qwen3-VL을 상속하는 Qwen3.5, Qwen3-VL-MoE, Cosmos3, Cosmos3-Edge, InternS1-Pro, InternS2-Preview, InternS2-Mobius, LFM3-VL, LFM3-Omni, ColQwen3, ColQwen3.5, Alpamayo2-Super, D3 프로세서에도 적용됩니다.
  동영상 수는 `--limit-mm-per-prompt.video`로 설정하세요. 프레임, 크기, 임베딩 관련 옵션만 설정하면 기본 동영상 수는 바뀌지 않습니다.
- Gemma 4와 EmbeddingGemma2는 각 클립을 처리하기 전에 동영상 패치 텐서에 필요한 바이트 수를 전처리 한도 계산에 미리 반영합니다. 개별 텐서가 메모리에 남아 있는 동안 이 텐서들을 이어 붙인 출력에 필요한 메모리도 계산합니다.
  EmbeddingGemma2에서 프로세서가 프레임을 직접 샘플링하도록 설정하면 샘플링 후 남길 프레임 수를 기준으로 계산합니다.

## 방화벽으로 외부에 노출된 vLLM 시스템 보호하기 {#security-and-firewalls-protecting-exposed-vllm-systems}

vLLM은 보안에 취약한 네트워크 서비스를 사설 네트워크 안에 격리할 수 있도록 설계되었습니다.
하지만 vLLM이 의존하는 패키지나 기반 프레임워크가 보안에 취약한 서비스를 열고 모든 네트워크 인터페이스에서 연결을 받을 수 있습니다. 경우에 따라 vLLM은 이러한 동작을 직접 제어할 수 없습니다.

특히 주의해야 할 구성 요소는 vLLM이 분산 통신에 사용하는 `torch.distributed`입니다. vLLM을 단일 호스트에서 실행할 때도 이 기능을 사용합니다.
vLLM이 [PyTorch의 TCP 초기화 방식](https://docs.pytorch.org/docs/stable/distributed.html#tcp-initialization)을 사용하면 PyTorch는 기본적으로 모든 네트워크 인터페이스에서 연결을 수신하는 `TCPStore`를 생성합니다.
따라서 별도의 보호 조치가 없으면 이 시스템에 연결할 수 있는 호스트는 어느 네트워크 인터페이스를 통해 접속하든 해당 서비스에 접근할 가능성이 있습니다.

**PyTorch에서는 `torch.distributed`를 어떤 방식으로 사용하든 기본적으로 안전하지 않다고 간주해야 합니다.** 이는 PyTorch 팀이 의도한 동작이며, 팀에서도 이 점을 알고 있습니다.

### 방화벽 설정 지침 {#firewall-configuration-guidance}

vLLM 시스템을 보호하는 가장 좋은 방법은 꼭 필요한 서비스만 네트워크에 노출되도록 방화벽을 설정하는 것입니다.
대부분의 경우 다음 지침을 따르세요.

- **API 서버가 연결을 받는 TCP 포트만 예외로 두고, 들어오는 연결은 모두 차단하세요.**

- `torch.distributed`나 KV 캐시 전송 등 내부 통신에 사용하는 포트에는 신뢰할 수 있는 호스트나 네트워크에서만 접근할 수 있도록 설정하세요.

- 내부 포트를 공용 인터넷이나 신뢰할 수 없는 네트워크에 절대로 노출하지 마세요.

방화벽을 설정하는 구체적인 방법은 운영체제나 애플리케이션 플랫폼의 문서를 참고하세요.

## API 키 인증의 한계 {#api-key-authentication-limitations}

### 개요 {#overview}

`--api-key` 옵션이나 `VLLM_API_KEY` 환경 변수로 vLLM HTTP 서버에 API 키 인증을 설정할 수 있습니다.
이 인증은 **경로가 `/v1`, `/v2`, `/inference` 또는 `/cohere`로 시작하는 엔드포인트에만 적용됩니다**.
같은 HTTP 서버에는 인증 없이 접근할 수 있는 민감한 엔드포인트가 많습니다.

**vLLM 접근을 제어할 때 `--api-key`에만 의존하지 마세요.** 운영 환경에 배포하려면 추가 보안 조치가 필요합니다.

### 인증으로 보호되는 엔드포인트(API 키 필요) {#protected-endpoints-require-api-key}

`--api-key`를 설정하면 다음 엔드포인트에 접근할 때 Bearer 토큰으로 인증해야 합니다.

- `/v1/models` - 사용 가능한 모델 목록 조회
- `/v1/chat/completions` - 채팅 응답 생성
- `/v1/chat/completions/batch` - 채팅 응답 생성 요청 일괄 처리
- `/v1/chat/completions/render` - 채팅 요청을 모델이 처리할 수 있는 입력으로 변환합니다. 이 과정을 렌더링(render)이라고 합니다. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서도 사용할 수 있습니다.
- `/v1/chat/completions/derender` - 모델이 생성한 토큰을 채팅 응답 형식으로 변환합니다. 이 과정을 역렌더링(derender)이라고 합니다. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서도 사용할 수 있습니다.
- `/v1/completions` - 텍스트 완성 결과 생성
- `/v1/completions/render` - 텍스트 완성 요청을 모델 입력으로 변환합니다. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서도 사용할 수 있습니다.
- `/v1/completions/derender` - 모델이 생성한 토큰을 텍스트 완성 응답 형식으로 변환합니다. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서도 사용할 수 있습니다.
- `/v1/embeddings` - 임베딩 생성
- `/v1/audio/transcriptions` - 오디오를 텍스트로 변환
- `/v1/audio/translations` - 오디오 번역
- `/v1/messages` - Anthropic 호환 메시지 API
- `/v1/messages/render` - Anthropic 호환 메시지 렌더링. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서도 사용할 수 있습니다.
- `/v1/messages/count_tokens` - Anthropic 메시지의 토큰 수 계산
- `/v1/responses` - 응답 생성
- `/v1/responses/render` - 필요한 정보를 모두 담은 응답 생성 요청 렌더링. `vllm serve`에서는 `--enable-scale-out`을 설정한 경우에만 사용할 수 있습니다. `vllm launch render`에서는 명시적으로 비활성화하지 않는 한 사용할 수 있습니다.
- `/v1/responses/{response_id}` - 응답 조회
- `/v1/responses/{response_id}/cancel` - 응답 생성 취소
- `/v1/decisions` - 텍스트 기반 의사 결정 API
- `/v1/score` - 점수 계산 API
- `/v1/rerank` - 순위 재조정 API
- `/v1/systemone` - 구조화된 의사 결정 API
- `/v1/load_lora_adapter` - LoRA 어댑터 로드. 모델의 동작이 달라질 수 있습니다. `--enable-lora`와 `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True`를 모두 설정한 경우에만 사용할 수 있습니다.
- `/v1/unload_lora_adapter` - LoRA 어댑터 언로드. 모델의 동작이 달라질 수 있습니다. `--enable-lora`와 `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True`를 모두 설정한 경우에만 사용할 수 있습니다.
- `/inference/v1/generate` - 완성 결과 생성. `--enable-scale-out` 또는 `--tokens-only`를 설정하면 사용할 수 있습니다. 둘 다 설정하지 않으면 서버는 활성화 방법을 안내하는 HTTP 403 응답을 반환합니다.
- `/cohere/v2/chat/render` - Cohere Chat v2 요청 렌더링. `VLLM_ENABLE_COHERE_API=1`을 설정하고 `--enable-scale-out` 또는 `--tokens-only` 중 하나를 지정해야 합니다.
- `/v2/embed` - Cohere Embed API
- `/v2/rerank` - Cohere Rerank API

### 인증으로 보호되지 않는 엔드포인트(API 키 불필요) {#unprotected-endpoints-no-api-key-required}

다음 엔드포인트는 `--api-key`를 설정해도 **인증을 요구하지 않습니다**.

**추론 엔드포인트**

- `/invocations` - SageMaker 호환 엔드포인트(`/v1` 엔드포인트와 동일한 추론 함수로 요청 전달)
- `/generative_scoring` - 생성형 점수 계산 API
- `/pooling` - 풀링 API
- `/classify` - 분류 API
- `/score` - 점수 계산 API(`/v1` 접두사가 없는 경로)
- `/rerank` - 순위 재조정 API(`/v1` 접두사가 없는 경로)

**LoRA 어댑터 엔드포인트(`--enable-lora`와 `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True`를 모두 설정한 경우에만 사용 가능)**

다음 SageMaker 호환 경로는 인증이 필요한 `/v1/load_lora_adapter` 및 `/v1/unload_lora_adapter` 엔드포인트와 동일한 요청 처리 함수(핸들러)를 호출합니다. 하지만 이 두 SageMaker 경로에는 `--api-key` 인증이 적용되지 않습니다.

- `POST /adapters` - LoRA 어댑터 로드(모델 동작이 달라질 수 있음)
- `DELETE /adapters/{adapter_name}` - LoRA 어댑터 언로드

**운영 제어 엔드포인트(`"generate"` 작업을 지원하는 경우에만 사용 가능)**

- `/scale_elastic_ep` - 처리 규모 조정(scaling) 시작
- `/is_scaling_elastic_ep` - 처리 규모 조정이 진행 중인지 확인
- `/checkpoint/prepare` - 프로세스 체크포인트(checkpoint) 생성 준비. 서빙이 중단되며 `--enable-sleep-mode`가 필요합니다.
- `/checkpoint/restore` - 프로세스 체크포인트 생성 후 복원(`--enable-sleep-mode` 필요)
- `/checkpoint/status` - 서버의 체크포인트 생성 준비 여부 확인(`--enable-sleep-mode` 필요)
- `/abort_requests` - 처리 중인 요청 중단. 진행 중이던 작업은 손실됩니다. `--tokens-only`를 설정하면 사용할 수 있습니다. 그 외에는 인증이 필요한 `/inference/v1/abort_requests`를 사용하세요.
- `/fault_tolerance/apply` - 여러 분산 프로세스(랭크)에 걸쳐 장애 복구 시작. 내결함성(fault tolerance)을 활성화한 경우에 사용할 수 있습니다.
- `/fault_tolerance/status` - 장애 복구 상태 조회(내결함성을 활성화한 경우에 사용 가능)

**유틸리티 엔드포인트**

- `/metrics` - 모델, 처리량, 대기열, KV 캐시 통계를 포함한 Prometheus 지표
- `/kv_event_sources` - 데이터 병렬 랭크별 KV 이벤트 발행자 설정 조회. KV 이벤트를 설정한 경우 내부 전송 엔드포인트가 노출될 수 있습니다.
- `/tokenize` - 텍스트를 토큰으로 변환(`--enable-scale-out` 설정 여부와 관계없이 사용 가능)
- `/detokenize` - 토큰을 텍스트로 변환
- `/health` - 상태 점검
- `/health_generate` - 생성 준비 상태 점검(작업을 처리하지 않는 엔진에서 GPU 검사 실행)
- `/ping` - SageMaker 상태 점검
- `/version` - 버전 정보
- `/load` - 서버 부하 지표

**토크나이저 정보 엔드포인트(`--enable-tokenizer-info-endpoint`를 설정한 경우에만 사용 가능)**

이 엔드포인트는 **`--enable-tokenizer-info-endpoint` 옵션을 설정한 경우에만 사용할 수 있습니다**. 채팅 템플릿이나 토크나이저 설정 등 민감한 정보가 노출될 수 있습니다.

- `/tokenizer_info` - 채팅 템플릿과 설정을 비롯한 토크나이저의 상세 정보 조회

**개발용 엔드포인트(`VLLM_SERVER_DEV_MODE=1`인 경우에만 사용 가능)**

다음 엔드포인트는 **환경 변수 `VLLM_SERVER_DEV_MODE`를 `1`로 설정한 경우에만 사용할 수 있습니다**.
개발과 디버깅을 위한 기능이므로 일반 트래픽을 처리하는 운영 환경에서는 절대 활성화하지 마세요.
목록에서 `/pause`부터 `/get_world_size`까지는 이 모드에서만 등록되는 강화 학습(RL)용 엔드포인트입니다. 따라서 [강화 학습](../training/README.md)용으로 배포할 때는 이 모드를 활성화해야 합니다.
이때 서버를 운영하는 방법은 [노출할 엔드포인트 최소화](#1-minimize-exposed-endpoints)를 참고하세요.

- `/server_info` - 서버의 상세 설정 조회
- `/reset_prefix_cache` - 프리픽스 캐시(prefix cache) 초기화(서비스에 지장을 줄 수 있음)
- `/reset_mm_cache` - 멀티모달 캐시 초기화(서비스에 지장을 줄 수 있음)
- `/reset_encoder_cache` - 인코더 캐시 초기화(서비스에 지장을 줄 수 있음)
- `/sleep` - 엔진을 절전 모드로 전환(서비스 거부 발생)
- `/wake_up` - 엔진의 절전 모드 해제
- `/is_sleeping` - 엔진의 절전 모드 여부 확인
- `/collective_rpc` - 엔진에서 임의의 원격 프로시저 호출(RPC) 메서드 실행(매우 위험)
- `/pause` - 생성 일시 중지(서비스 거부 발생)
- `/resume` - 생성 재개
- `/is_paused` - 생성 일시 중지 여부 확인
- `/abort_requests` - 처리 중인 요청 중단. `request_ids`가 비어 있으면 처리 중인 요청을 모두 중단합니다. 개발 모드에서는 이 엔드포인트가 `--tokens-only`용 엔드포인트를 대체합니다.
- `/init_weight_transfer_engine` - 가중치 전송 엔진 초기화
- `/shutdown_weight_transfer_engine` - 가중치 전송 엔진 종료
- `/start_weight_update` - 가중치 업데이트 시작
- `/start_draft_weight_update` - 초안 모델(draft model)의 가중치 업데이트 시작
- `/update_weights` - 모델 가중치 업데이트(모델 동작이 달라질 수 있음)
- `/finish_weight_update` - 가중치 업데이트 완료
- `/update_weight_version` - 서버가 보고할 가중치 버전 설정
- `/weight_info` - 현재 가중치 버전 조회
- `/weight_checker` - 모델 가중치의 체크섬(checksum)을 계산하거나 가중치를 비교하거나 모든 가중치를 0으로 초기화합니다. 모델의 동작이 달라질 수 있습니다.
- `/get_world_size` - 분산 처리에 참여하는 전체 프로세스 수(world size) 조회

**프로파일러 엔드포인트(`--profiler-config`로 프로파일링을 활성화한 경우에만 사용 가능)**

다음 엔드포인트는 프로파일링을 활성화한 경우에만 사용할 수 있습니다. 로컬 개발 환경에서만 사용하세요.

- `/start_profile` - PyTorch 프로파일러 시작
- `/stop_profile` - PyTorch 프로파일러 중지

**`/invocations` 엔드포인트에는 특히 주의하세요.** 인증으로 보호되는 `/v1` 엔드포인트와 동일한 추론 기능을 인증 없이 사용할 수 있기 때문입니다.

### 보안에 미치는 영향 {#security-implications}

vLLM HTTP 서버에 접근할 수 있는 공격자는 다음과 같은 작업을 수행할 수 있습니다.

1. `/invocations`, `/generative_scoring`, `/pooling`, `/classify`, `/score`, `/rerank` 등 인증이 적용되는 경로 밖의 엔드포인트를 통해 **인증을 우회하고** 자격 증명 없이 임의의 추론을 실행할 수 있습니다.
2. 토큰 없이 `/scale_elastic_ep`를 호출해 **서비스 거부를 유발할 수 있습니다**. `/abort_requests`도 `--tokens-only`를 설정한 경우에는 토큰 없이 호출해 같은 문제를 일으킬 수 있습니다.
3. **운영 제어 기능에 접근해** 서버 상태를 조작할 수 있습니다. 예를 들어 `/scale_elastic_ep`를 통해 처리 규모 조정을 시작할 수 있습니다.
4. **`--enable-tokenizer-info-endpoint`가 설정된 경우** 채팅 템플릿을 비롯한 민감한 토크나이저 설정에 접근할 수 있습니다. 이로 인해 프롬프트 엔지니어링 전략이나 기타 구현 세부 정보가 노출될 수 있습니다.
5. **`VLLM_SERVER_DEV_MODE=1`이 설정된 경우** `/collective_rpc`를 통해 임의의 RPC 명령을 실행할 수 있습니다. 캐시를 초기화하거나 엔진을 절전 모드로 전환할 수도 있습니다. 생성을 일시 중지하거나 처리 중인 모든 요청을 중단할 수도 있습니다. 또한 강화 학습용 엔드포인트로 모델 가중치를 변경할 수 있으며, 서버의 상세 설정에도 접근할 수 있습니다.

### 권장 보안 조치 {#recommended-security-practices}

#### 1. 노출할 엔드포인트 최소화 {#1-minimize-exposed-endpoints}

**일반 트래픽을 처리하는 운영 환경에서는 절대 `VLLM_SERVER_DEV_MODE=1`로 설정하지 마세요.**
개발용 엔드포인트를 활성화하면 다음과 같은 매우 위험한 작업이 가능해집니다.

- `/collective_rpc`를 통한 임의의 RPC 실행
- 서비스에 지장을 줄 수 있는 캐시 조작
- 서버의 상세 설정 노출

예외적으로 vLLM HTTP 서버를 사용해 [강화 학습](../training/README.md)을 진행하려면 `VLLM_SERVER_DEV_MODE=1`로 설정해야 합니다.
이때는 학습 프로그램(trainer)과 해당 프로그램이 사용하는 신뢰할 수 있는 사설 네트워크에서만 서버 포트에 접근할 수 있도록 제한하세요.
신뢰할 수 없는 클라이언트의 요청을 처리하는 데 같은 서버를 사용하지 마세요.

마찬가지로 운영 환경에서는 프로파일러 엔드포인트를 절대 활성화하지 마세요.

**`--enable-tokenizer-info-endpoint`를 사용할 때 주의하세요.** 토크나이저 설정 정보를 공개해야 하는 경우에만 `/tokenizer_info` 엔드포인트를 활성화하세요.
이 엔드포인트는 채팅 템플릿과 토크나이저 설정을 공개하므로 민감한 구현 세부 정보나 프롬프트 엔지니어링 전략이 노출될 수 있습니다.

#### 2. 리버스 프록시 뒤에 배포 {#2-deploy-behind-a-reverse-proxy}

가장 효과적인 방법은 nginx, Envoy, Kubernetes Gateway와 같은 리버스 프록시(reverse proxy) 뒤에 vLLM을 배포하는 것입니다. 프록시는 다음과 같이 설정하세요.

- 최종 사용자에게 노출할 엔드포인트만 허용 목록에 명시적으로 추가하세요.
- 인증을 요구하지 않는 추론 및 운영 제어 엔드포인트를 포함해 그 밖의 모든 엔드포인트를 차단하세요.
- 프록시 계층에서 추가 인증, 요청 수 제한(rate limiting), 로그 기록을 적용하세요.

## 요청 매개변수에 따른 리소스 사용량 제한 {#request-parameter-resource-limits}

일부 API 요청 매개변수는 리소스 사용량에 큰 영향을 미칩니다. 이를 악용하면 서버 리소스가 고갈될 수 있습니다.
예를 들어 `n` 매개변수는 `/v1/completions`와 `/v1/chat/completions` 엔드포인트에서 요청 한 건당 서로 독립적인 출력 시퀀스를 몇 개 생성할지 지정합니다.
엔진이 할당하는 메모리 용량과 CPU 및 GPU 사용 시간은 `n`에 비례합니다. 이 값이 너무 크면 호스트의 메모리가 부족해지고 서버가 다른 요청을 처리하지 못할 수 있습니다.

이러한 위험을 줄이기 위해 vLLM은 `n`의 상한을 정하고, 상한을 초과하는 요청은 엔진에 전달하기 전에 거부합니다. 상한은 `VLLM_MAX_N_SEQUENCES` 환경 변수로 조정할 수 있으며 기본값은 **16384**입니다.

Python 프런트엔드의 `/v1/responses`와 `/v1/responses/render` 엔드포인트는 `input` 목록을 검증하다가 유효하지 않은 항목을 처음 발견하면 즉시 검증을 중단하고 HTTP 400을 반환합니다. 오류 응답에는 해당 항목에 관한 세부 정보가 여러 개 포함될 수 있습니다.

생성 요청에는 다음 제한도 적용됩니다.
생성 중단 조건으로 지정할 수 있는 문자열 수는 `VLLM_MAX_STOP_STRINGS`(4)로, 토큰 ID 수는 `VLLM_MAX_STOP_TOKEN_IDS`(128)로 제한합니다. 금지어 수는 `VLLM_MAX_NUM_BAD_WORDS`(128)로 제한합니다.
`VLLM_MAX_BAD_WORDS_TOTAL_TOKENS`(1024)는 모든 금지어를 토큰화했을 때의 전체 토큰 수를 제한합니다.

### 권장 사항 {#recommendations}

- **외부에 공개된 배포 환경**에서는 요청 한 건이 미치는 영향을 줄이기 위해 워크로드에 맞게 `VLLM_MAX_N_SEQUENCES`를 설정하는 방안을 고려하세요. 예를 들어 `64` 또는 `128`로 설정할 수 있습니다.
- **리버스 프록시 계층**에서도 요청 본문을 검증하고 단위 시간당 요청 수를 제한하는 방안을 고려하세요. vLLM에 내장된 제한 기능과 함께 사용하면 악의적인 요청을 더 효과적으로 제한할 수 있습니다.
- **모니터링**을 통해 요청별 리소스 사용량을 추적하고 악용이 의심되는 비정상적인 패턴이 있는지 확인하세요.

### 요청별 멀티모달 인수 {#per-request-multimodal-arguments}

기본적으로 API 서버 엔드포인트는 요청에 포함된 `mm_processor_kwargs`나 `media_io_kwargs` 중 하나라도 비어 있지 않으면 해당 요청을 거부합니다.
이 인수로 이미지, 동영상, 오디오의 로드, 크기 조절, 샘플링, 전처리 방식을 바꿀 수 있습니다. 신뢰할 수 없는 클라이언트가 이 동작을 제어하면 CPU, GPU 또는 메모리 사용량이 과도하게 늘어날 수 있습니다.
배포 환경을 구성할 때는 서버 수준의 `--mm-processor-kwargs`와 `--media-io-kwargs`를 계속 사용할 수 있습니다.

요청마다 서버 설정을 재정의하는 기능을 다시 허용하려면 `--trust-request-mm-kwargs` 옵션을 지정해 서버를 시작하세요. 이 옵션은 API 클라이언트를 신뢰할 수 있는 배포 환경에서만 사용하세요.
신뢰할 수 없는 클라이언트에 노출된 엔드포인트에서는 이 옵션을 활성화하지 마세요.

Rust 프런트엔드의 gRPC `GenerateRequest`는 이 옵션 없이도 `media_io_kwargs`를 허용합니다. [gRPC 인터페이스](#grpc-interface)는 신뢰할 수 있는 호출자만 사용한다는 전제하에 동작하기 때문입니다.
이때 지원하는 설정은 `video.fps`뿐이며, 동영상별 프레임 수 상한은 그대로 적용됩니다.

### P2P KV 오프로딩(KV offloading)의 피어 세션 제한 {#p2p-kv-offload-peer-session-limits}

`OffloadingConnector`에 `TieringOffloadingSpec`과 `p2p` 보조 계층을 설정하면 API 요청의 `kv_transfer_params`를 통해 P2P 통신 상대인 피어(peer)의 주소를 받습니다.
제한이 없으면 API에 접근할 수 있는 공격자가 연결 요청을 수신하지 않는 서로 다른 피어 주소를 대량으로 제출할 수 있습니다.
주소마다 ZeroMQ 소켓이 필요하므로 ZeroMQ 컨텍스트에 할당된 소켓이 모두 소진되면 EngineCore가 비정상 종료될 수 있습니다.

이를 방지하기 위해 vLLM은 다음 제한을 적용합니다. 각 한도는 환경 변수로 조정할 수 있습니다.

| 환경 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `VLLM_P2P_MAX_PEERS` | `128` | 동시에 유지할 수 있는 최대 P2P 피어 세션 수입니다. 한도에 도달하면 인바운드와 아웃바운드 모두 새 피어 연결을 거부합니다. |
| `VLLM_P2P_HANDSHAKE_TIMEOUT_S` | `30` | 새로 연결된 피어가 P2P 핸드셰이크(handshake)를 완료할 때까지 기다리는 시간(초)입니다. 이 시간이 지나도 연결만 유지되고 통신 준비가 끝나지 않은 세션은 종료합니다. |
| `VLLM_P2P_IDLE_TIMEOUT_S` | `300` | P2P 세션의 유휴 시간 한도(초)입니다. 대기 중인 작업이나 메시지가 없는 상태로 이 시간이 지나면 세션이 정리 대상이 됩니다. 단, `VLLM_P2P_MAX_PEERS`로 정한 전체 연결 슬롯 중 빈 슬롯이 8개 이하일 때만 유휴 세션을 정리합니다. `0`으로 설정하면 유휴 세션을 정리하지 않습니다. |
| `VLLM_P2P_TRANSFER_STALL_TIMEOUT_S` | `20` | P2P 쓰기(WRITE) 작업의 제한 시간(초)입니다. 이 시간을 초과하면 해당 피어에 장애가 발생한 것으로 간주해 새 WRITE 작업을 보내지 않고 세션을 종료합니다. 지연된 전송에 할당한 메모리는 전송이 완전히 멈출 때까지 해제하지 않습니다. `0`으로 설정하면 이 제한을 비활성화합니다. |

ZMQ 소켓 오류나 핸드셰이크 실패로 연결을 맺지 못하더라도 엔진은 계속 실행됩니다. 이때 해당 요청은 로컬 프리필(prefill)로 전환됩니다.

**권장 사항**

- **P2P를 활성화하고 외부에 공개한 배포 환경**에서는 정상적으로 접속할 것으로 예상되는 피어 수에 맞춰 `VLLM_P2P_MAX_PEERS`를 낮추세요. 예를 들어 `16` 또는 `32`로 설정할 수 있습니다.
- **보안에 민감한 배포 환경**에서는 클라이언트가 피어 주소를 직접 지정하는 일을 원천적으로 차단하는 방안을 고려하세요. 이를 위해 API 요청에서 `kv_transfer_params`를 제거하거나 검증하는 리버스 프록시 뒤에 vLLM을 배포할 수 있습니다.

## 도구 서버 및 MCP 보안 {#tool-server-and-mcp-security}

vLLM은 `--tool-server` 인수로 외부 도구 서버에 연결할 수 있습니다. 이렇게 하면 모델이 Responses API(`/v1/responses`)를 통해 도구를 호출할 수 있습니다. 도구 서버는 모델 아키텍처에 관계없이 모든 모델에서 사용할 수 있습니다.

**모든 도구 서버는 기본적으로 비활성화되어 있습니다.** 사용하려는 도구 서버는 설정에서 명시적으로 활성화해야 합니다.

### 내장 데모 도구(GPT-OSS) {#built-in-demo-tools-gpt-oss}

`--tool-server demo`를 지정하면 도구 호출을 지원하는 모든 모델에서 내장 데모 도구를 사용할 수 있습니다.
도구를 실제로 구현한 코드는 vLLM에 포함되어 있지 않습니다. 이 코드는 별도로 설치하는 [`gpt-oss`](https://github.com/openai/gpt-oss) 패키지에서 제공합니다.
vLLM은 도구 호출을 `gpt-oss`에 전달하는 간단한 래퍼(wrapper)를 제공합니다.

- **코드 인터프리터**(`python`)는 `gpt_oss.tools.python_docker`를 통해 Docker에서 Python 코드를 실행합니다.
- **웹 브라우저**(`browser`)는 Exa API로 검색하며 `EXA_API_KEY`가 필요합니다. 검색에는 `gpt_oss.tools.simple_browser`를 사용합니다.

#### 코드 인터프리터(Python 도구)의 보안 위험 {#code-interpreter-python-tool-security-risks}

코드 인터프리터는 모델이 생성한 코드를 Docker 컨테이너 안에서 실행합니다. 이 컨테이너에는 **기본적으로 네트워크 격리가 설정되어 있지 않습니다**.
컨테이너는 호스트의 Docker 네트워크 설정(예를 들어 기본 브리지 네트워크 또는 `--network=host`)을 그대로 따르므로 다음과 같은 위험이 있습니다.

- 컨테이너에서 호스트 네트워크와 LAN에 접근할 수 있습니다.
- 공격자가 서버 측 요청 위조(SSRF)를 통해 컨테이너에서 접근할 수 있는 내부 서비스를 악용할 수 있습니다.
- 클라우드 메타데이터 서비스(예를 들어 `169.254.169.254`)에 접근할 수 있습니다.
- 컨테이너에서 취약한 내부 서비스(예를 들어 `torch.distributed` 엔드포인트)에 접근할 수 있다면 공격자가 컨테이너를 통해 해당 서비스를 공격할 수 있습니다.

특히 주의해야 하는 이유는 실행할 코드를 모델이 직접 생성하고, 악의적인 입력(프롬프트 인젝션)이 이 과정에 영향을 미칠 수 있기 때문입니다.

#### 내장 도구 사용 제어 {#controlling-built-in-tool-availability}

내장 데모 도구는 다음 두 설정으로 제어합니다.

1. **`--tool-server demo`**를 지정하면 내장 데모 도구인 브라우저와 Python 코드 인터프리터를 활성화합니다.

2. **`VLLM_GPT_OSS_SYSTEM_TOOL_MCP_LABELS`**는 Responses API에서 `mcp` 도구 유형으로 내장 도구를 요청할 때 어떤 도구를 허용할지 지정하는 목록입니다. 다음 레이블 중 허용할 값을 쉼표로 구분해 입력하세요.
    - `container` — 컨테이너 도구
    - `code_interpreter` — Python 코드 실행 도구
    - `web_search_preview` — 웹 검색 및 브라우저 도구

    이 변수를 설정하지 않거나 값을 비워 두면 MCP 도구 유형으로 요청한 내장 도구는 하나도 활성화되지 않습니다.

Python 코드 인터프리터만 비활성화하려면 `code_interpreter`를 `VLLM_GPT_OSS_SYSTEM_TOOL_MCP_LABELS`에서 제외하세요.

GPT-OSS의 Python 도구는 참조 구현입니다. 운영 환경에 배포할 때는 **더 엄격한 격리를 보장하는 코드 실행 샌드박스를 직접 구현하는 방안도 고려하세요.** 자세한 내용은 [GPT-OSS 문서](https://github.com/openai/gpt-oss?tab=readme-ov-file#python)를 참고하세요.

## LoRA 동적 로드 {#dynamic-lora-loading}

vLLM이 실행되는 동안에도 `/v1/load_lora_adapter`와 `/v1/unload_lora_adapter` API 엔드포인트를 통해 LoRA 어댑터를 로드하거나 언로드할 수 있습니다.
이 기능은 **기본적으로 비활성화되어 있습니다**. 사용하려면 `--enable-lora` 옵션과 `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True` 환경 변수를 모두 설정해야 합니다.

**LoRA 동적 로드는 안전하지 않은 작업입니다. 신뢰할 수 없는 클라이언트가 접근할 수 있는 배포 환경에서는 이 기능을 활성화하지 마세요.**
이 기능을 반드시 활성화해야 한다면 리버스 프록시나 네트워크 수준의 접근 제어를 사용해 신뢰할 수 있는 관리자만 접근할 수 있도록 제한하세요.
이 제한은 `/v1/load_lora_adapter`와 `/v1/unload_lora_adapter` 엔드포인트는 물론 이에 대응하는 SageMaker 호환 `/adapters` 경로에도 적용해야 합니다.
최종 사용자에게 이 엔드포인트를 노출하지 마세요. LoRA 어댑터 설정 방법은 [LoRA 어댑터 문서](../features/lora.md)를 참고하세요.

## 엔드포인트 플러그인 {#endpoint-plugins}

vLLM은 `vllm.endpoint_plugins` 진입점(entry point) 그룹을 통해 vLLM 소스 트리 외부에서 정의한 HTTP 라우트를 로드할 수 있습니다. 작성 방법은 [엔드포인트 플러그인](../design/endpoint_plugins.md)을 참고하세요.
엔드포인트 플러그인은 임의의 FastAPI 라우트를 등록할 수 있습니다. 여기에는 `EngineClient.collective_rpc`를 통해 엔진에 접근하는 라우트도 포함됩니다.
따라서 플러그인은 서버가 신뢰하는 코드의 일부로 취급해야 합니다. 플러그인이 샌드박스에 격리되어 있거나 이미 검토를 마쳤다고 가정해서는 안 됩니다.

**엔드포인트 플러그인은 기본적으로 로드되지 않습니다.**
다른 vLLM 플러그인 그룹(`vllm.general_plugins`, `vllm.platform_plugins` 등)은 `VLLM_PLUGINS`로 범위를 제한하지 않으면 발견한 플러그인을 모두 로드합니다.
엔드포인트 플러그인은 `VLLM_PLUGINS`에 이름을 명시하지 않으면 **하나도 로드되지 않습니다**.
`VLLM_SERVER_DEV_MODE`로 제어하는 개발용 엔드포인트도 운영 환경에서는 기본적으로 비활성화됩니다. 두 기능 모두 운영자가 명시적으로 활성화한 경우에만 사용할 수 있습니다.

### 권장 보안 조치 {#recommended-security-practices_1}

1. **신뢰할 수 있는 플러그인만 허용 목록에 추가하세요.** `VLLM_PLUGINS`에 실행할 플러그인의 정확한 이름을 지정하세요. 와일드카드는 절대 사용하지 마세요. 다른 배포 환경의 허용 목록을 복사하기 전에 목록에 있는 각 플러그인이 어떤 작업을 수행하는지 반드시 검토하세요.
2. **배포 전에 라우트를 점검하세요.** 플러그인의 `attach_router`는 어떤 경로에도 라우트를 추가할 수 있습니다. 기존 `/v1/*` 경로와 같은 경로를 지정할 수도 있습니다.
   현재는 라우트 충돌을 차단하지 않습니다. 이 문제는 RFC [#46565](https://github.com/vllm-project/vllm/issues/46565)의 후속 작업으로 추적하고 있습니다.
   따라서 악의적이거나 버그가 있는 플러그인이 **기존 핵심 라우트 대신 요청을 처리**하면서 아무런 알림 없이 동작을 바꿀 수 있습니다.
   `/plugins/<plugin-name>/...`처럼 고유한 접두사 아래에 라우트를 정의하는 플러그인을 우선 사용하고, `/v1/...`을 재사용하는 플러그인은 피하세요. 실제로 어떤 라우트가 요청을 처리하는지 확실히 알아야 한다면 서버 시작 후 `app.routes`를 확인하세요.
3. **플러그인 라우트도 기본적으로 인증 없이 접근할 수 있다고 가정하세요.** `--api-key`는 경로가 `/v1`, `/v2`, `/inference` 또는 `/cohere`로 시작하는 경우에만 적용됩니다([API 키 인증의 한계](#api-key-authentication-limitations) 참고).
   이 접두사로 시작하지 않는 플러그인 라우트에는 플러그인이 자체 인증을 구현한 경우에만 인증이 적용됩니다. 리버스 프록시 뒤에 vLLM을 배포하고 외부에 공개하려는 플러그인 라우트만 프록시의 허용 목록에 추가하세요.
4. **`vllm.general_plugins`와의 연동도 확인하세요.** 엔진에 새 기능을 추가해야 하는 플러그인은 엔진 측 코드를 `vllm.general_plugins`를 통해 별도의 플러그인으로 제공합니다.
   따로 제한하지 않으면 모든 워커 프로세스가 이 그룹에 속한 플러그인을 전부 로드합니다. 엔드포인트 플러그인을 허용 목록에 추가하는 것만으로는 이와 연동되는 엔진 측 플러그인까지 제한할 수 없습니다. 두 플러그인을 모두 검토하세요.
5. **종료를 요청하는 플러그인 라우트에는 인증을 적용하세요.** `--api-key`는 `/plugins/<plugin-name>/...` 같은 플러그인 라우트를 보호하지 않습니다.
   `state.request_shutdown()`은 현재 프로세스의 종료를 요청합니다. 플러그인이 라우트 핸들러에서 이 함수를 호출한다면 해당 라우트에 반드시 인증을 적용해야 합니다. 그렇지 않으면 포트에 접근할 수 있는 모든 클라이언트가 서버를 중지할 수 있습니다.

## gRPC 인터페이스 {#grpc-interface}

vLLM은 별도의 TCP 포트에서 gRPC `Inference`, `Control`, `KvEvents` 서비스를 제공합니다. `--grpc-port` 옵션을 지정한 경우에만 gRPC 서버가 시작되고 이 서비스들이 활성화됩니다. gRPC 리스너는 HTTP 서버와 같은 호스트 주소에 바인딩됩니다.

**경고 — gRPC 인터페이스는 기본적으로 안전하지 않습니다.** 인증, 권한 확인, 암호화 기능이 없습니다.
신뢰할 수 있는 네트워크 내에서 같은 위치에 배포된 서비스끼리만 사용하는 비공개 내부 인터페이스로 취급하세요.
gRPC 포트를 공개 인터넷이나 신뢰할 수 없는 클라이언트에 노출하지 마세요.
gRPC 인터페이스를 활성화한다면 네트워크 수준에서 접근을 제어하세요. 예를 들어 방화벽 규칙을 적용하거나, 네트워크를 분할하거나, 격리된 사설 네트워크에 배포할 수 있습니다.

### 보안에 미치는 영향 {#security-implications_1}

gRPC 포트에 접근할 수 있는 공격자는 다음과 같은 작업을 수행할 수 있습니다.

1. `Generate` 및 `GenerateStream` RPC를 통해 자격 증명 없이 **임의의 추론을 실행**할 수 있습니다.
2. `Control` 서비스를 통해 **엔진 상태를 변경**할 수 있습니다. 예를 들어 생성을 일시 중지하거나, 엔진을 절전 모드로 전환하거나, 프리픽스 캐시를 초기화할 수 있습니다.
   프로파일러나 강화 학습 가중치 업데이트가 설정되어 있으면 해당 작업도 시작할 수 있습니다. HTTP `/reset_prefix_cache` 라우트와 달리 `ResetPrefixCache`에는 `VLLM_SERVER_DEV_MODE`가 필요하지 않습니다.
3. 생성 요청을 제한 없이 제출해 **GPU 및 컴퓨팅 리소스를 소모**할 수 있습니다.
4. `Control.Shutdown`을 통해 **관리 대상 엔진을 중지**하거나 gRPC 인터페이스의 버그를 악용해 서비스 거부를 일으킬 수 있습니다.
5. KV 캐시 이벤트가 활성화되어 있으면 `KvEvents.SubscribeKvEvents`를 통해 **다른 사용자의 프롬프트 토큰과 출력 토큰을 읽을** 수 있습니다. 이벤트에 캐시된 모든 블록의 토큰 ID가 포함되기 때문입니다.

### 권장 사항 {#recommendations_1}

- gRPC 기반 추론이 꼭 필요한 경우에만 `--grpc-port`를 활성화하세요.
- 신뢰할 수 있는 호스트나 서비스만 gRPC 포트에 접근할 수 있도록 하세요.
- 방화벽 규칙을 사용해 gRPC 포트에 대한 외부 접근을 차단하세요.
- gRPC 전용으로 별도의 내부 네트워크 인터페이스를 사용하는 방안을 고려하세요.
- KV 캐시 이벤트와 `--grpc-port`를 모두 활성화하면 Rust 프런트엔드는 각 엔진이 비공개 주소로도 이벤트를 발행하도록 합니다.
  프런트엔드가 연결하는 모든 엔진이 프런트엔드와 같은 노드에서 실행되는 경우에는 프로세스 간 통신(IPC) 소켓을 사용합니다.
  그 외에는 각 엔진이 실행되는 노드의 IP 주소에 있는 TCP 포트를 사용합니다. 단, `VLLM_USE_RUST_FRONTEND=1 vllm serve`로 실행하면 다른 노드에 있는 엔진만 TCP 포트를 사용합니다.
  이 포트로도 동일한 토큰 ID가 전송되므로 gRPC 포트와 마찬가지로 접근을 제한하세요.

## 캐시 디렉터리 보안 {#cache-directory-security}

vLLM은 캐시 디렉터리가 **비공개이며 신뢰할 수 있다**고 가정합니다.
vLLM은 캐시 내용이 변조되지 않았는지 암호학적으로 검증하지 않고 그대로 불러옵니다. 캐시에는 불러올 때 임의의 코드가 실행될 수 있는 형식의 데이터도 포함될 수 있습니다.
따라서 신뢰할 수 없는 사용자나 프로세스가 vLLM 캐시 디렉터리에 쓸 수 있으면 vLLM을 비정상 종료시키거나 임의의 코드를 실행하게 할 수 있습니다.

**신뢰할 수 없는 사용자와 vLLM 캐시 디렉터리를 공유하거나 신뢰할 수 없는 스토리지에서 캐시 디렉터리를 마운트하지 마세요.** 캐시 디렉터리도 vLLM 설치 환경 자체와 같은 수준으로 주의해서 관리하세요.

[`ExampleConnector`](../features/disagg_prefill.md)는 KV 캐시 데이터를 디스크에 기록하므로 신뢰할 수 있는 테스트 환경에서만 사용하세요. `shared_storage_path`는 테스트를 실행하는 vLLM 프로세스끼리만 공유하는 비공개 디렉터리로 설정하세요.

### 캐시 디렉터리 설정 {#cache-directory-configuration}

기본적으로 대부분의 캐시 디렉터리는 하나의 루트 디렉터리 아래에 있습니다. `VLLM_CACHE_ROOT`를 변경하면 이 설정을 상속하는 모든 기능의 기본 캐시 위치가 바뀝니다.
`torch.compile` 캐싱은 기본적으로 활성화되어 있습니다. 이 경우 vLLM은 `TRITON_CACHE_DIR`도 이 루트 아래의 디렉터리를 가리키도록 변경합니다.
컴파일 캐싱을 비활성화하면 Triton은 자체 기본 경로(`~/.triton/cache`)를 사용합니다.

| 환경 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `VLLM_CACHE_ROOT` | `~/.cache/vllm` | vLLM이 관리하는 캐시의 기본 디렉터리입니다. `XDG_CACHE_HOME`이 설정되어 있으면 이를 반영해 기본 경로를 정합니다. |
| *(torch.compile)* | `$VLLM_CACHE_ROOT/torch_compile_cache/` | 사전 컴파일(AOT)한 모델, Inductor 그래프, Triton 커널의 컴파일 캐시입니다. `VLLM_DISABLE_COMPILE_CACHE`를 `1`로 설정하면 비활성화됩니다. |
| `VLLM_FLASHINFER_AUTOTUNE_CACHE_DIR` | 관리형 API는 `~/.cache/flashinfer/autotune/`, 기존 API는 `$VLLM_CACHE_ROOT/flashinfer_autotune_cache/<flashinfer-version>/<arch>/<cache-hash>/` | 이 값을 설정하면 FlashInfer의 두 자동 튜닝 캐시 API 모두 지정한 경로를 사용합니다. |
| `VLLM_ASSETS_CACHE` | `$VLLM_CACHE_ROOT/assets/` | 토크나이저 파일 등 다운로드한 리소스를 저장합니다. |
| `VLLM_XLA_CACHE_PATH` | `$VLLM_CACHE_ROOT/xla_cache/` | XLA/TPU 컴파일 캐시입니다. |
| `VLLM_MEDIA_CACHE` | *(비활성화)* | 다운로드한 미디어(이미지, 동영상, 오디오)를 저장하는 캐시입니다. 이 환경 변수를 명시적으로 설정해야 활성화됩니다. |

### 권장 사항 {#recommendations_2}

- vLLM 프로세스를 실행하는 사용자만 `VLLM_CACHE_ROOT`를 읽고 쓸 수 있도록 **파일 접근 권한을 제한하세요**. 의존 패키지가 사용하는 다른 캐시 디렉터리에도 같은 제한을 적용하세요. 예를 들어 컴파일 캐싱을 비활성화한 경우에는 `~/.triton`도 해당합니다.
- **신뢰할 수 없는 출처에서 캐시 내용을 복사하지 마세요.** 여러 환경에 캐시 산출물을 배포한다면 신뢰할 수 있는 빌드 파이프라인에서 생성한 것인지 확인하세요.
- **컨테이너에 배포할 때** 캐시 디렉터리를 컨테이너에 마운트한다면 볼륨의 원본을 신뢰할 수 있는지 확인하세요.

## FIPS 호환성 {#fips-compatibility}

미국 연방 정보 처리 표준(FIPS) 준수 여부는 여러 요인에 따라 달라집니다. vLLM을 배포하는 것만으로 FIPS 요구 사항을 자동으로 충족하지는 않습니다.
최근에는 FIPS를 활성화한 호스트에서 미승인 알고리즘이 차단되더라도 vLLM이 *비정상 종료 없이 실행*되도록 개선했습니다. 이 개선만으로 FIPS 준수가 보장되지는 않습니다.
배포 환경이 FIPS 요구 사항을 충족하는지는 호스트 운영체제, Python의 `hashlib` 및 `ssl` 모듈이 사용하는 OpenSSL 공급자, 설치한 선택적 의존성에 따라 달라집니다.

### FIPS 관련 설정 {#fips-relevant-configuration}

FIPS를 활성화한 호스트에서 vLLM을 실행한다면 다음 옵션으로 FIPS 승인 알고리즘을 선택하세요.

- **멀티모달 입력 해싱** — `--mm-hasher-algorithm`(설정 필드 `mm_hasher_algorithm`)의 기본값인 `blake3`는 FIPS 승인을 받지 않았습니다. FIPS를 활성화한 환경에서는 `sha256` 또는 `sha512`로 설정하세요.
- **프리픽스 캐시 해싱** — `--prefix-caching-hash-algo`(설정 필드 `prefix_caching_hash_algo`)를 `sha256` 또는 `sha256_cbor`로 설정하세요. `xxhash`와 `xxhash_cbor` 옵션은 FIPS 승인을 받지 않았습니다.
- **TLS 암호 스위트(cipher suite)** — `--ssl-ciphers`를 사용해 API 서버의 TLS 핸드셰이크에서 해당 환경의 정책에 부합하는 FIPS 승인 암호 스위트만 허용하세요.

### 보안과 무관한 용도로 쓰는 MD5가 차단될 때의 자동 전환 {#automatic-fallback-for-non-security-md5-use}

vLLM은 일부 코드에서 설정값의 해시처럼 보안과 무관한 캐시 키를 생성할 때 MD5를 사용합니다.
이때 `usedforsecurity=False`를 전달합니다. OpenSSL 공급자가 MD5 사용을 전면 차단하면 SHA-256으로 자동 전환합니다.
자세한 내용은 `safe_hash()` 함수를 참고하세요. 이 함수는 `vllm/utils/hashing.py`에 정의되어 있습니다.
사용자가 따로 조치할 필요는 없습니다. 이 설명은 감사 담당자와 보안 검토자가 코드에서 MD5를 사용하는 부분과 그 목적을 파악할 수 있도록 제공한 것입니다.

### FIPS 미승인 해시 구현을 제공하는 의존성 {#dependencies-that-provide-non-fips-hash-implementations}

일부 의존성은 FIPS 승인을 받지 않은 해시 구현을 제공합니다. vLLM은 해당 알고리즘을 선택한 경우에만 이 구현을 호출합니다.
암호 기술 사용을 엄격하게 통제하는 환경이라면 해당 코드가 실행되지 않도록 설정했는지 확인하는 것이 좋습니다. 정책상 패키지 설치도 금지된다면 해당 패키지가 설치되어 있지 않은지도 확인하세요.

- `blake3` — 현재 `requirements/common.txt`에 포함되어 있어 표준 설치 과정에서 함께 설치됩니다.
  vLLM은 `mm_hasher_algorithm=blake3`(기본값)일 때만 이 패키지를 사용하며, 실제로 필요한 시점에 불러옵니다.
  `--mm-hasher-algorithm sha256` 또는 `--mm-hasher-algorithm sha512`로 설정하면 이 패키지의 FIPS 미승인 코드는 실행되지 않습니다.
  정책상 이 패키지를 설치한 상태로 두는 것까지 금지된다면 vLLM 설치 후 해당 패키지를 제거하세요. blake3 이외의 알고리즘을 선택하면 vLLM은 계속 정상 작동합니다.
- `xxhash` — `requirements/common.txt`에 포함되지 않은 선택적 의존성입니다. `xxhash` 기반 프리픽스 캐시 알고리즘을 선택한 경우에만 불러옵니다. 이 패키지를 설치하지 말고 `sha256` 기반 프리픽스 캐시 알고리즘을 선택하세요.

### 해싱 외에 FIPS 준수를 위해 고려할 사항 {#beyond-hashing-other-fips-considerations}

vLLM에서 FIPS 설정을 명시적으로 반영하는 부분은 해싱 관련 코드입니다. 배포 환경에서 FIPS를 준수하려면 vLLM 외부의 여러 요인도 고려해야 합니다.
운영자는 플랫폼 팀 및 보안 팀과 함께 다음 사항을 검토하세요.

- **호스트의 암호화 공급자** — Python의 `hashlib` 및 `ssl` 모듈이 FIPS 설정을 따르려면 Python이 호스트 운영체제에서 제공하는 FIPS 검증 OpenSSL 공급자 또는 이에 준하는 공급자와 링크되어 있어야 합니다.
  vLLM은 자체 공급자를 포함하지 않으며 호스트에 구성된 공급자를 그대로 사용합니다.
- **API 서버의 TLS** — OpenAI 호환 API 서버는 TLS 연결을 종단할 때 Python의 `ssl` 모듈을 통해 호스트의 OpenSSL을 사용합니다.
  `--ssl-ciphers`로 해당 환경의 FIPS 정책에 맞게 암호 스위트를 제한하세요. 서버 인증서를 발급할 때 FIPS에서 승인한 알고리즘과 키 크기를 사용했는지도 확인하세요.
- **아웃바운드 HTTPS** — 모델과 리소스를 다운로드할 때도(예를 들어 `huggingface_hub` 사용 시) 호스트의 동일한 TLS 스택을 사용합니다. 따라서 공급자와 암호 스위트에 관한 고려 사항도 같습니다.
- **노드 간 통신은 기본적으로 암호화되지 않습니다.** [노드 간 통신](#inter-node-communication)에서 설명했듯이 PyTorch Distributed, KV 캐시 전송, 데이터 병렬 처리에 사용하는 채널은 트래픽을 암호화하지 않습니다.
  전송 중인 데이터에 FIPS 승인 암호화를 적용해야 하는 환경에서는 vLLM 내부 채널만으로 이 요구 사항을 충족할 수 없습니다. 반드시 vLLM 외부에서 보호 조치를 적용하세요.
  예를 들어 상호 TLS(mTLS) 사이드카를 사용하거나 FIPS 검증을 받은 모듈에서 IPsec 연결을 종단할 수 있습니다.
  네트워크 격리는 여러 단계로 시스템을 보호하는 심층 방어에 유용합니다. 다만 데이터 자체를 암호화하지 않으므로 네트워크 격리만으로는 전송 중인 데이터에 FIPS 승인 암호화를 적용하라는 요구 사항을 충족할 수 없습니다.
- **자체 OpenSSL을 포함하는 의존성** — 일부 Python 휠(wheel)은 특정 OpenSSL 빌드를 정적으로 링크합니다. 이 빌드는 FIPS를 활성화한 호스트에서 커널의 FIPS 자체 테스트에 실패할 수 있습니다(`FATAL FIPS SELFTEST FAILURE`).
  알려진 예로 `opencv-python-headless`가 있으며, 다른 manylinux 휠에서도 같은 문제가 발생할 수 있습니다. FIPS로 인한 시작 오류를 해결할 때는 설치된 휠에 어떤 암호화 라이브러리가 포함되어 있는지 점검하세요.
- **가속기 및 머신 러닝 라이브러리** — PyTorch, CUDA, cuDNN, NCCL 등의 암호화 방식과 FIPS 준수 여부는 vLLM과 별개로 결정됩니다.
  NVIDIA는 일부 라이브러리에 대해 FIPS 검증을 받은 빌드를 제공합니다. vLLM은 해당 빌드만 사용하도록 버전을 고정하지 않으므로 운영자가 직접 빌드를 선택하고 검증해야 합니다.
- **vLLM에서 FIPS 검토 대상에 *포함되지 않는* 항목** — Python, NumPy, PyTorch의 난수 생성기로 토큰 샘플링에 필요한 난수를 생성하는 작업은 암호화 용도가 아니므로 FIPS 적용 범위에서 제외됩니다.
  pickle로 직렬화한 캐시 데이터의 보안 문제는 [캐시 디렉터리 보안](#cache-directory-security)에서 별도로 다룹니다.

요약하면 위 설정을 통해 vLLM이 미승인 알고리즘을 사용하지 않도록 할 수 있습니다. 또한 자동 전환 기능 덕분에 FIPS를 활성화한 호스트에서도 vLLM이 비정상 종료되지 않고 실행됩니다.
전체 시스템의 FIPS 준수 여부를 판단하려면 vLLM과 함께 호스트 운영체제, 암호화 공급자, 의존 패키지가 다시 사용하는 패키지(전이 의존성), 네트워크 아키텍처까지 배포 환경 전반을 살펴야 합니다.

## Ray 클러스터의 신뢰 모델과 환경 변수 전파 {#ray-cluster-trust-model-and-environment-variable-propagation}

### 신뢰에 관한 전제 {#trust-assumption}

vLLM은 Ray 클러스터 전체를 하나의 신뢰 도메인(trust domain)으로 간주합니다.
즉, 액터(actor)나 태스크(task)를 제출하는 등 클러스터에서 코드를 실행할 수 있는 모든 주체를 드라이버(driver)나 API 서버 프로세스와 같은 수준으로 신뢰합니다.
따라서 같은 Ray 클러스터 안에서는 vLLM이 드라이버의 자격 증명을 워커 프로세스로부터 **격리하지 않습니다**.

이 전제는 [Ray의 보안 모델](https://docs.ray.io/en/latest/ray-security/index.html)과 일치합니다.
Ray 클러스터에 연결할 수 있는 사용자는 누구나 클러스터의 어느 노드에서든 임의의 코드를 실행할 수 있습니다.
이미 워커 노드에서 코드를 자유롭게 실행할 수 있는 만큼, 환경 변수 전파만 제한해서는 실질적인 보안 경계를 만들 수 없습니다.

### 드라이버에서 워커로 환경 변수 전파 {#driver-to-worker-environment-variable-propagation}

여러 노드에 vLLM을 배포하고 `RayExecutorV2`를 사용하면 vLLM은 드라이버 프로세스의 환경 변수를 원격 Ray 워커에 전달합니다.
워커는 이 환경 변수를 통해 정상 작동에 필요한 설정을 받습니다. 예를 들어 vLLM 설정, NCCL 튜닝 값, 접근이 제한된 모델을 다운로드하는 데 필요한 Hugging Face 토큰이 여기에 해당합니다.

vLLM은 `get_driver_env_vars()` 함수를 사용해 **차단 목록(denylist)에 있는 변수만 제외하고 모두 복사**합니다. 이 함수는 `vllm/v1/executor/ray_env_utils.py`에 정의되어 있습니다.
드라이버의 `os.environ`에 있는 환경 변수 중 워커별로 설정하는 일부 변수와 운영자가 이름을 명시해 제외한 변수는 워커로 보내지 않습니다. 나머지는 모두 전달합니다.

워커는 전달받은 환경 변수를 `setdefault` 방식으로 적용합니다. 워커 환경에 없는 변수만 추가하며 이미 설정된 값은 절대 덮어쓰지 않습니다.

### 환경 변수 전파에 주의해야 하는 경우 {#when-this-matters}

운영자가 `HF_TOKEN`, 클라우드 스토리지 키, 레지스트리 토큰, 내부 서비스 토큰 등의 자격 증명을 드라이버나 API 서버에서만 사용하려는 경우가 있습니다.
예를 들어 GPU 워커가 드라이버와 다른 노드, 파드(pod) 또는 신뢰 도메인에서 실행되는 경우입니다.
이때도 기본 설정에서는 해당 자격 증명이 워커 환경으로 복사됩니다.
같은 노드에서 워커와 동일한 운영체제 사용자 계정으로 실행되는 다른 프로세스가 이 자격 증명을 읽을 수도 있습니다. Linux에서 `/proc/<pid>/environ`을 통해 읽는 경우가 그 예입니다.

Ray 워커를 드라이버보다 덜 신뢰하는 환경이라면, 기본 설정에서는 환경 변수 격리가 **강제되지 않는다는 점**에 유의하세요.

### 보안 강화 권장 사항 {#hardening-recommendations}

다음 방법으로 Ray 워커에 전달할 환경 변수를 제한할 수 있습니다.

#### 1. 설정 파일로 차단 목록 지정하기 {#1-denylist-via-configuration-file}

`$VLLM_CONFIG_ROOT/ray_non_carry_over_env_vars.json`에 JSON 파일을 만드세요. 기본 경로는 `~/.config/vllm/ray_non_carry_over_env_vars.json`입니다. 워커에 전달하지 않을 환경 변수의 이름을 다음과 같이 배열로 작성하세요.

```json
[
  "HF_TOKEN",
  "AWS_SECRET_ACCESS_KEY",
  "AWS_SESSION_TOKEN",
  "GOOGLE_APPLICATION_CREDENTIALS",
  "AZURE_CLIENT_SECRET",
  "REGISTRY_TOKEN",
  "MY_INTERNAL_SERVICE_KEY"
]
```

이 목록에 있는 변수는 드라이버에서 워커로 **복사되지 않습니다**.

#### 2. 드라이버 환경 변수 최소화하기 {#2-minimize-driver-environment}

자격 증명은 드라이버의 셸 환경에 설정하는 대신 시크릿 관리 도구(secrets manager), 마운트한 파일 또는 짧은 시간만 실행되는 하위 프로세스를 통해 전달하세요.
이렇게 해서 vLLM이 시작될 때 `os.environ`에 자격 증명이 남아 있지 않도록 하세요.

#### 3. 네트워크와 프로세스 격리하기 {#3-network-and-process-isolation}

- 워커 노드에서 `procfs`를 통해 볼 수 있는 정보를 제한하세요. `/proc`을 `hidepid=2` 옵션으로 마운트하면 다른 사용자의 프로세스 정보가 숨겨집니다. 이 설정만으로는 같은 사용자 ID(UID)로 실행되는 프로세스 간의 접근을 차단할 수 없습니다.
  예를 들어 파드 간에 `/proc`을 격리하는 컨테이너 런타임을 사용해 UID가 같은 프로세스끼리도 서로의 `/proc/<pid>/environ`을 읽지 못하도록 하세요.
- 드라이버와 워커를 서로 다른 운영체제 사용자 계정으로 실행하세요. 또는 서로 다른 컨테이너에서 UID가 겹치지 않도록 실행하세요.

#### 4. Ray 클러스터 접근 제한하기 {#4-limit-ray-cluster-access}

Ray 클러스터에 접근할 수 있는 권한은 곧 임의의 코드를 실행할 수 있는 권한입니다. 신뢰할 수 있는 주체만 클러스터에 작업을 제출할 수 있도록 하세요.

- Ray의 TLS 인증을 사용해 클러스터에 참여할 수 있는 대상을 제한하세요.
- Ray 클러스터를 격리된 네트워크 세그먼트에 배치하세요.
- 신뢰할 수 없는 네트워크에 Ray 클라이언트 포트나 대시보드를 노출하지 마세요.

## 멀티테넌트 배포 {#multi-tenant-deployments}

여러 고객이나 조직이 하나의 서비스를 공유할 때 각 고객이나 조직을 테넌트(tenant)라고 합니다. vLLM은 같은 서버 프로세스를 공유하는 테넌트를 서로 격리하지 않습니다.
서로 다른 호출자의 요청을 함께 스케줄링하고 같은 캐시를 사용합니다.
`cache_salt` 같은 옵션으로 테넌트 간에 발생하는 일부 위험을 줄일 수 있지만, 이런 옵션만으로 테넌트가 격리되지는 않습니다.

테넌트를 서로 격리해야 한다면 배포 구조 자체에서 격리를 보장하세요.

- 테넌트별로 전용 vLLM 인스턴스를 실행하세요.
- vLLM 앞에 게이트웨이(gateway)를 배치해 호출자를 인증하세요. 게이트웨이에서 `cache_salt`와 멀티모달 `uuid` 값 등 클라이언트가 제공한 캐시 식별자가 해당 테넌트 안에서만 유효하도록 제한하세요.

## 캐시 솔팅(cache salting)으로 프리픽스 캐시의 타이밍 부채널 완화 {#prefix-cache-timing-side-channel-mitigation-cache-salting}

### 배경 {#background}

프리픽스 캐싱은 프롬프트의 앞부분(프리픽스)이 같은 요청끼리 KV 캐시 블록을 재사용하는 기능입니다.
멀티테넌트 배포 환경에서는 이 기능이 타이밍 부채널(timing side channel)이 됩니다. 즉, 처리 시간의 차이로 다른 사용자의 정보를 유추할 수 있습니다([CVE-2025-46570](https://github.com/vllm-project/vllm/security/advisories/GHSA-4qjh-9fv9-r85r)).

프리픽스가 이미 캐시되어 있으면 프리필이 빨라져 첫 토큰이 나오기까지 걸리는 시간(TTFT)이 짧아집니다.
같은 백엔드를 공유하는 공격자는 이 시간 차이를 측정해 자신이 추측한 프리픽스가 다른 사용자의 캐시된 프롬프트 앞부분과 일치하는지 추론할 수 있습니다.
연구에 따르면 프리픽스가 8토큰에 불과해도 이 시간 차이로 일치 여부를 거의 완벽하게 구분할 수 있습니다(ROC AUC 0.99).
자세한 내용은 [Leaking Secrets from Prefix Caches](https://arxiv.org/html/2411.18191v1)를 참고하세요.

### 캐시 솔팅 {#cache-salting}

vLLM에 요청을 보낼 때 `cache_salt` 매개변수로 솔트(salt) 값을 지정할 수 있습니다.
vLLM은 첫 번째 KV 캐시 블록의 해시를 계산할 때 이 값을 함께 사용합니다. 따라서 솔트가 같은 요청끼리만 캐시된 프리픽스 블록을 공유할 수 있습니다.
구현에 관한 자세한 내용은 [자동 프리픽스 캐싱](../design/prefix_caching.md)을 참고하세요.

`cache_salt`는 OpenAI 호환 Chat Completions, Completions, Responses 및 풀링 엔드포인트에서 사용할 수 있습니다. 풀링에는 임베딩, 분류, 점수 계산이 포함됩니다. Anthropic의 `/v1/messages`, 구조화된 의사 결정용 `/v1/systemone`, 생성형 점수 계산용 `/generative_scoring` 엔드포인트에서도 사용할 수 있습니다.

#### OpenAI Python 클라이언트에서 사용하기 {#usage-with-the-openai-python-client}

```python
response = client.chat.completions.create(
    model=model,
    messages=messages,
    extra_body={
        "cache_salt": "per-user-or-per-tenant-secret",
    },
)
```

#### 요청 본문에 직접 지정하기 {#usage-with-a-raw-request}

```json
{
  "model": "meta-llama/Llama-3-8b",
  "messages": [
    {"role": "user", "content": "Hello"}
  ],
  "cache_salt": "per-user-or-per-tenant-secret"
}
```

### 솔트 값 선택하기 {#how-to-choose-a-salt-value}

솔트는 비밀로 관리하세요.
다른 테넌트의 솔트를 추측하거나 입수한 공격자는 여전히 해당 테넌트를 대상으로 타이밍 공격을 할 수 있습니다.
사용자 이름이나 계정 ID처럼 예측 가능한 식별자는 피하세요. 예측하기 어려울 만큼 긴 난수 값을 사용하세요. 예를 들어 base64 문자 43개에 해당하는 256비트 난수를 사용할 수 있습니다.

어떤 요청끼리 캐시를 공유해도 되는지에 따라 솔트의 적용 범위를 정하세요.

- **사용자별 격리** — 사용자마다 고유한 무작위 솔트를 사용하면 한 사용자가 다른 사용자의 캐시 정보를 추론하는 일을 방지할 수 있습니다.
- **그룹별 공유** — 같은 조직에 속한 사용자처럼 서로의 캐시된 프리픽스를 재사용해도 되는 사용자끼리는 하나의 무작위 솔트를 공유합니다.
- **솔트 미사용** — `cache_salt`를 생략하면 모든 요청이 캐시된 프리픽스를 공유할 수 있는 기본 동작이 유지됩니다. 단일 테넌트 배포 환경이나 프리픽스를 비공개로 유지할 필요가 없는 경우에 적합합니다.

### 권장 사항 {#recommendations_3}

- **멀티테넌트 배포** — 모든 요청에 `cache_salt`를 지정하세요. 서로 격리해야 하는 테넌트마다 다른 비밀값을 사용하세요.
- **단일 테넌트 배포** — 캐시 솔팅이 필요하지 않으므로 캐시 적중률(cache hit rate)을 극대화하려면 솔트를 생략해도 됩니다.
- 솔트를 적용하면 같은 솔트를 사용하는 요청끼리만 캐시된 블록을 재사용할 수 있어 캐시 효율이 떨어집니다. 정보 보호와 성능 사이의 균형을 고려해 솔트를 공유할 범위를 정하세요.

## 멀티모달 미디어 UUID 보안 {#multimodal-media-uuid-security}

### 배경 {#background_1}

멀티모달 콘텐츠의 각 항목(`image_url`, `input_audio`, `video`, `image_embeds`, `audio_embeds`, `vision_chunk`)에는 `uuid` 필드를 선택적으로 지정할 수 있습니다.
이 필드를 지정하면 vLLM은 미디어의 원본 바이트를 해싱하는 대신 해당 값을 미디어 항목의 캐시 식별자로 사용합니다.
이렇게 하면 같은 미디어가 여러 요청에 포함되더라도 대용량 미디어 데이터를 매번 다시 해싱할 필요가 없습니다. 이 필드는 클라이언트가 멀티모달 입력의 캐시를 제어하는 주된 수단입니다.

### 클라이언트의 책임 {#client-responsibility}

**다른 사람이 추측할 수 없는 UUID를 생성할 책임은 클라이언트에 있습니다.**
순차적으로 증가하는 카운터나 짧은 문자열, 파일 이름이나 사용자 ID처럼 예측 가능한 식별자는 피하세요. 암호학적으로 안전한 난수 값을 사용하세요. 예를 들어 Python의 `uuid.uuid4()`로 UUIDv4를 생성할 수 있습니다.

### 멀티테넌트 환경의 위험 {#multi-tenant-risk}

여러 호출자가 같은 vLLM 서버를 공유하는 멀티테넌트 배포 환경을 가정해 보겠습니다. 두 호출자가 서로 다른 미디어에 같은 `uuid`를 지정하면 두 요청이 하나의 캐시 항목을 공유하게 됩니다.
두 요청 모두 먼저 도착한 요청의 미디어를 사용하므로 다음과 같은 문제가 발생합니다.

- **무결성(integrity)** — 나중에 도착한 요청의 미디어는 아무런 알림 없이 폐기됩니다. 그 대신 먼저 도착한 요청의 미디어를 처리해 캐시에 저장한 결과가 사용됩니다.
- **기밀성(confidentiality)** — 다른 호출자의 UUID를 의도적으로 재사용하면 해당 호출자의 미디어에서 생성한 출력을 받게 됩니다.

이 문제는 멀티모달 프로세서 캐시, 인코더 출력 캐시, 프리픽스 캐시 블록 해시에 모두 적용됩니다.
클라이언트는 같은 서버를 사용하는 모든 호출자 사이에서 UUID가 중복되지 않도록 해야 합니다.

### `cache_salt`로 보호 강화하기 {#extra-protection-with-cache_salt}

테넌트 간 격리를 강화하려면 각 요청에 `cache_salt`를 지정하세요. 자세한 내용은 위의 [프리픽스 캐시의 타이밍 부채널 완화](#prefix-cache-timing-side-channel-mitigation-cache-salting)를 참고하세요.
vLLM은 프리픽스 캐시 블록의 해시를 계산할 때 솔트를 함께 사용합니다. 따라서 UUID가 충돌해도 솔트가 다른 요청끼리는 캐시된 프리픽스 블록을 공유할 수 없습니다.

`cache_salt`는 기본적으로 전달되지 않으므로 사용하려면 직접 지정해야 합니다.

### 권장 사항 {#recommendations_4}

- **멀티테넌트 배포** — 미디어 항목마다 항상 암호학적으로 안전한 난수로 UUID를 생성하세요. 심층 방어를 위해 `cache_salt`에도 테넌트별 비밀값을 지정하세요.
- **단일 테넌트 배포** — 미디어 내용이 다르면 UUID도 서로 다르게 지정하세요. 테넌트 간 위협이 없으면 `cache_salt`는 필요하지 않습니다.
- **기본 동작** — `uuid`를 생략하면 vLLM이 미디어 바이트의 해시를 캐시 식별자로 사용하므로 요청마다 미디어를 해싱해야 합니다. 이렇게 하면 호출자 간에 우연히 식별자가 충돌하는 일을 방지할 수 있지만 테넌트를 서로 격리하지는 못합니다. [멀티테넌트 배포](#multi-tenant-deployments)를 참고하세요.

## 보안 취약점 신고 {#reporting-security-vulnerabilities}

vLLM에서 보안 취약점을 발견했다고 생각되면 프로젝트의 보안 정책에 따라 신고해 주세요.
보안 문제 신고 방법과 프로젝트의 보안 정책에 관한 자세한 내용은 [vLLM 보안 정책](https://github.com/vllm-project/vllm/blob/main/SECURITY.md)을 참고하세요.
