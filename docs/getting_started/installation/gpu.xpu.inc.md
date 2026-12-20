<!-- markdownlint-disable MD041 -->
--8<-- [start:installation]

vLLM은 Intel GPU 플랫폼에서 기본적인 모델 추론과 서빙을 우선 지원합니다.

--8<-- [end:installation]
--8<-- [start:requirements]

- 지원 하드웨어는 Intel Data Center GPU와 Intel ARC GPU입니다.
- [vllm-xpu-kernels](https://github.com/vllm-project/vllm-xpu-kernels) 패키지는 Intel GPU에서 vLLM을 실행하는 데 필요한 모든 vLLM 전용 커널을 제공합니다.
- Python 3.14가 필요합니다.

--8<-- [end:requirements]
--8<-- [start:set-up-using-python]

이 장치에서 새 Python 환경을 만들 때 추가로 설정할 사항은 없습니다.

--8<-- [end:set-up-using-python]
--8<-- [start:pre-built-wheels]

미리 빌드한 vLLM XPU용 wheel은 `wheels.vllm.ai`에 게시됩니다. 각 XPU wheel
인덱스에는 아래에서 설명하는 `triton==3.7.2+xpu` 호환 패키지도 들어 있습니다.
PyTorch XPU 패키지는 PyTorch XPU 인덱스에서 제공하므로 두 인덱스의 URL이 모두 필요합니다.

#### 최신 코드 설치하기 {#install-the-latest-code_2}

다음 명령으로 main 브랜치의 최신 코드에서 빌드한 wheel을 설치합니다.

```bash
uv pip install vllm --extra-index-url https://wheels.vllm.ai/nightly/xpu --extra-index-url https://download.pytorch.org/whl/xpu --index-strategy unsafe-best-match
```

#### 특정 커밋 설치하기 {#install-specific-revisions_2}

동작이 바뀌거나 성능이 저하된 시점을 이진 탐색으로 찾는 등 이전 커밋의 wheel이 필요하다면 URL에 커밋 해시를 지정하세요.

```bash
export VLLM_COMMIT=730bd35378bf2a5b56b6d3a45be28b3092d26519 # use full commit hash from the main branch
uv pip install vllm --extra-index-url https://wheels.vllm.ai/${VLLM_COMMIT}/xpu --extra-index-url https://download.pytorch.org/whl/xpu --index-strategy unsafe-best-match
```

--8<-- [end:pre-built-wheels]
--8<-- [start:build-wheel-from-source]

- 먼저 필요한 [드라이버](https://dgpu-docs.intel.com/driver/installation.html#installing-gpu-drivers)를 설치하세요.
- 다음으로 vLLM XPU 백엔드를 빌드하는 데 필요한 Python 패키지를 설치하세요. Intel oneAPI 의존성은 `torch-xpu`를 설치할 때 자동으로 설치됩니다. [PyTorch XPU 시작하기](https://docs.pytorch.org/docs/stable/notes/get_start_xpu.html)를 참고하세요.
- vllm-xpu-kernels v0.1.10부터는 호환성 문제를 피하기 위해 드라이버를 [Compute Runtime 26.18](https://github.com/intel/compute-runtime/releases/tag/26.18.38308.1)로 업그레이드하는 것이 좋습니다.

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
pip install --upgrade pip
pip install -v -r requirements/xpu.txt
```

- 이제 vLLM XPU 백엔드를 설치하세요.

```bash
VLLM_TARGET_DEVICE=xpu pip install --no-build-isolation -e . -v
```

!!! note "참고"
    `requirements/xpu.txt`는 `triton==3.7.2+xpu`로 버전을 고정합니다.
    `https://wheels.vllm.ai/xpu`에서 제공하는 이 호환 패키지는
    실제 Intel XPU 구현인 `triton-xpu`를 자동으로 선택합니다.
    `xgrammar` 같은 일부 간접 의존성이
    배포 패키지의 이름을 반드시 `triton`으로 요구하기 때문입니다.
    이 호환 패키지가 없으면 XPU에서도 PyPI의 NVIDIA 전용 `triton`이 설치되어
    연산 결과가 잘못되거나 실행 중 문제가 발생할 수 있습니다.
    `triton`이나 `triton-xpu`를 직접 제거하고 다시 설치할 필요는 없습니다.
    `pip install`과 `uv pip install --index-strategy unsafe-best-match` 모두
    올바른 패키지를 자동으로 선택합니다.

--8<-- [end:build-wheel-from-source]
--8<-- [start:pre-built-images]

vLLM은 배포용 Docker 이미지를 제공합니다.
이 이미지로 OpenAI 호환 서버를 실행할 수 있습니다. Docker Hub의 [vllm/vllm-openai-xpu](https://hub.docker.com/r/vllm/vllm-openai-xpu/tags)에서 받을 수 있습니다.

- `vllm/vllm-openai-xpu:latest`는 v0.26.0부터 제공되는 안정 릴리스입니다.
- `vllm/vllm-openai-xpu:nightly`는 최신 개발 브랜치에서 빌드한 미리보기 버전입니다. 최신 기능과 수정 사항이 필요할 때 사용하세요.

```bash
docker run --rm \
    --network=host \
    --device /dev/dri:/dev/dri \
    -v /dev/dri/by-path:/dev/dri/by-path \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    --env "HF_TOKEN=$HF_TOKEN" \
    --ipc=host \
    --privileged \
    vllm/vllm-openai-xpu:<tag> \
    --model Qwen/Qwen3-0.6B
```

Docker 이미지를 개발 환경으로 사용하려면 진입점을 바꿔 대화형 세션으로 실행할 수 있습니다.

XPU 이미지에서는 `/vllm-workspace`(이전에는 `/workspace/vllm`)를
소스 체크아웃 경로이자 기본 작업 디렉터리로 사용합니다.

???+ console "명령어"
    ```bash
    docker run --rm -it \
        --network=host \
        --device /dev/dri:/dev/dri \
        -v /dev/dri/by-path:/dev/dri/by-path \
        -v ~/.cache/huggingface:/root/.cache/huggingface \
        --env "HF_TOKEN=$HF_TOKEN" \
        --ipc=host \
        --privileged \
        --entrypoint /bin/bash \
        vllm/vllm-openai-xpu:<tag>
    ```

### vLLM Recipes로 서빙하기 {#serve-with-vllm-recipes}

XPU 이미지에서는 [vLLM Recipes](https://recipes.vllm.ai/) 배포 도구로
모델과 대상 하드웨어에 맞는 공개 설정을 가져올 수 있습니다.
실행할 때 레시피를 가져오므로 새 레시피를 사용하더라도
이미지를 다시 빌드할 필요가 없습니다.

Recipes에서 모델을 선택한 다음 하드웨어 선택 메뉴에서 **Intel Arc Pro B70**을 선택하세요.
페이지 URL의 하드웨어 키(`?hardware=arc_pro_b70`)에 대응하는 인수는
`--hardware arc_pro_b70`입니다.

일반적인 서빙에는 이미지의 기본 진입점을 유지하세요. 레시피로 서빙하려면
진입점을 `tools/recipes/serve_with_recipe.sh`로 바꾸세요.

```bash
docker run --rm \
    --network=host \
    --device /dev/dri:/dev/dri \
    -v /dev/dri/by-path:/dev/dri/by-path \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    --env "HF_TOKEN=$HF_TOKEN" \
    --ipc=host \
    --privileged \
    --entrypoint tools/recipes/serve_with_recipe.sh \
    vllm/vllm-openai-xpu:nightly \
    --model meta-llama/Llama-3.1-8B-Instruct \
    --hardware arc_pro_b70
```

Recipes 도구가 포함된 XPU 이미지를 사용하세요. 예를 들어 이 기능이 병합된 뒤 빌드한 나이틀리 이미지를 사용할 수 있습니다.
래퍼 스크립트는 프로세스에서 접근할 수 있는 XPU 하드웨어를 감지하도록 설정하고
`config.yml`과 `env.sh`를 생성한 뒤 `vllm serve`를 시작합니다.
레시피의 병렬 구성에 필요한 수만큼 장치가 보이는지 검사하지만,
모델과 KV 캐시를 담을 메모리가 충분한지는 시작할 때 따로 확인해야 합니다.

지원하는 레시피 유형, 변환기 옵션, GPU 구성을 고려한 선택적 TP/DP 설정과
동시 실행 수 및 스케줄러 매개변수 탐색 방법은
[Recipes 도구 문서](https://github.com/vllm-project/vllm/blob/main/tools/recipes/README.md)를 참고하세요.

--8<-- [end:pre-built-images]
--8<-- [start:build-image-from-source]

```bash
docker build -f docker/Dockerfile.xpu -t vllm-xpu-env --shm-size=4g .
docker run -it \
             --rm \
             --network=host \
             --device /dev/dri:/dev/dri \
             -v /dev/dri/by-path:/dev/dri/by-path \
             --ipc=host \
             --privileged \
             vllm-xpu-env
```

--8<-- [end:build-image-from-source]
--8<-- [start:supported-features]

XPU 플랫폼은 추론과 서빙에 **텐서 병렬화**를 지원하며, 온라인 서빙에서 **파이프라인 병렬화**를 베타 기능으로 제공합니다. 파이프라인 병렬화는 단일 노드에서 mp 백엔드로 지원합니다. 다음은 실행 예입니다.

```bash
vllm serve facebook/opt-13b \
     --dtype=bfloat16 \
     --max-model-len=1024 \
     --distributed-executor-backend=mp \
     --pipeline-parallel-size=2 \
     -tp=8
```

기본적으로 시스템에서 실행 중인 Ray 인스턴스를 찾지 못하면 `num-gpus`를 `parallel_config.world_size`로 설정해 인스턴스를 자동으로 시작합니다. 실행 전에 [examples/ray_serving/run_cluster.sh](https://github.com/vllm-project/vllm/blob/main/examples/ray_serving/run_cluster.sh) 도우미 스크립트를 참고해 Ray 클러스터를 미리 시작하는 것이 좋습니다.

--8<-- [end:supported-features]
--8<-- [start:distributed-backend]

PyTorch 2.8부터 XPU용 내장 백엔드로 **xccl**을 지원합니다. 따라서 XPU 플랫폼의 분산 백엔드는 torch 2.8 미만에서 **torch-ccl**을, 2.8 이상에서 **xccl**을 사용합니다.

--8<-- [end:distributed-backend]

<!-- upstream-blob: ec6ccc08f51b642d312556e7915bdf6cff9cd28b -->
