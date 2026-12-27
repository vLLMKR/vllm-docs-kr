# 문제 해결 {#troubleshooting}

<!-- upstream-blob: cf1e4206a030be269d23c1207cf430f08468c241 -->

이 문서에서는 vLLM을 사용할 때 발생할 수 있는 문제를 진단하고 해결하는 방법을 설명합니다.
버그를 발견한 것 같다면 먼저 [기존 이슈를 검색](https://github.com/vllm-project/vllm/issues?q=is%3Aissue)해 같은 문제가 이미 보고되었는지 확인하세요.
아직 보고되지 않았다면 [새 이슈를 등록](https://github.com/vllm-project/vllm/issues/new/choose)하고 문제와 관련된 정보를 최대한 자세히 적어 주세요.

!!! note "참고"
    디버깅 기능을 계속 켜 두면 시스템이 느려질 수 있습니다. 문제를 확인한 뒤에는 디버깅용으로 설정한 환경 변수를 모두 해제하거나 새 셸을 열어 이전 설정이 남지 않도록 하세요.

## 모델 다운로드가 멈춘 것처럼 보이는 경우 {#hangs-downloading-a-model}

모델이 디스크에 없으면 vLLM이 인터넷에서 모델을 다운로드합니다. 인터넷 연결 상태에 따라 다운로드에 시간이 걸릴 수 있습니다.
[`hf` CLI](https://huggingface.co/docs/huggingface_hub/en/guides/cli)로 먼저 모델을 다운로드한 다음, 모델을 저장한 로컬 경로를 vLLM에 전달하는 방법을 권장합니다. 이렇게 하면 다운로드 과정에서 문제가 발생하는지 따로 확인할 수 있습니다.

## 디스크에서 모델을 불러오다가 멈춘 것처럼 보이는 경우 {#hangs-loading-a-model-from-disk}

모델이 크면 디스크에서 불러오는 데 시간이 오래 걸릴 수 있습니다. 먼저 모델을 어디에 저장했는지 확인하세요.
일부 클러스터에서는 여러 노드가 분산 파일 시스템이나 네트워크 파일 시스템을 공유합니다. 이런 파일 시스템은 속도가 느릴 수 있습니다.
가능하면 모델을 로컬 디스크에 저장하세요. CPU 메모리 사용량도 확인하세요.
모델이 CPU 메모리를 많이 차지하면 운영체제가 메모리와 디스크 사이에서 데이터를 자주 옮기게 됩니다. 이렇게 스와핑(swapping)이 잦아지면 시스템이 느려질 수 있습니다.

!!! note "참고"
    `--load-format dummy` 인수를 지정하면 모델 가중치를 불러오는 단계를 건너뜁니다. 이때 실행이 빨라지는지 비교해 보면 모델을 다운로드하거나 불러오는 단계에서 지연이 발생하는지 확인할 수 있습니다.

## 메모리 부족 {#out-of-memory}

모델이 너무 커서 GPU 하나에 들어가지 않으면 메모리 부족(Out of Memory, OOM) 오류가 발생합니다. [메모리 사용량을 줄이는 방법](../configuration/conserving_memory.md)을 적용해 보세요.

### KV 캐시에 사용할 메모리가 부족한 경우 {#not-enough-memory-for-the-kv-cache}

vLLM 인스턴스가 사용할 수 있는 GPU 메모리의 한도는 GPU의 전체 메모리 용량에 `--gpu-memory-utilization` 값을 곱해 계산합니다. 이 한도는 해당 vLLM 인스턴스에만 적용됩니다.
모델 가중치와 활성값(activation)에 필요한 메모리를 먼저 할당하고, 한도 내에서 남은 메모리를 KV 캐시에 사용합니다.
KV 캐시에 모델이 지원하는 최대 길이의 요청 한 건을 처리할 공간조차 없으면 서버가 시작되지 않고 다음과 같은 오류가 발생합니다.

```text
ValueError: To serve at least one request with the model's max seq len (131072), (24.0 GiB KV cache is needed, which is larger than the available KV cache memory (12.52 GiB). Based on the available memory, the estimated maximum model length is 68000. ...
```

두 옵션 중 `--gpu-memory-utilization`은 사용할 수 있는 메모리의 양을, `--max-model-len`은 요청 한 건의 최대 길이를 조절합니다.

- `--gpu-memory-utilization`은 인스턴스의 메모리 한도를 결정합니다. 이 값을 높이면 KV 캐시에 사용할 수 있는 메모리가 늘어납니다.
- `--max-model-len`은 서버가 허용하는 요청의 최대 길이를 정합니다. 프롬프트와 출력의 토큰 수를 합쳐 길이를 계산합니다.
  이 값을 낮추면 KV 캐시의 크기는 그대로 유지되고 요청 한 건에 필요한 최대 메모리가 줄어듭니다. 그러면 현재 KV 캐시로도 서버를 시작할 수 있습니다. 단, 서버는 새 한도보다 긴 요청을 거부합니다.

서버를 시작하려면 다음 방법을 순서대로 시도해 보세요.

1. `--gpu-memory-utilization` 값이 1.0보다 작고 GPU를 사용하는 다른 작업이 없다면 이 값을 높이세요. CUDA와 ROCm에서는 기본적으로 확장형 KV 캐시(extensible KV cache)를 사용합니다. 이 캐시를 사용할 때 값을 따로 지정하지 않으면 기본값은 1.0이고, 그 외에는 0.92입니다. 어떤 경우에 1.0보다 낮은 값이 필요한지는 [GPU 메모리 사용률](../configuration/optimization.md#gpu-memory-utilization)을 참고하세요.
2. `--max-model-len`을 실제로 처리해야 하는 요청 중 가장 긴 요청의 길이까지 낮추세요. 오류 메시지에 표시된 예상 최대 길이는 상한을 알려 주는 값입니다. 실제로 필요한 길이가 더 짧으면 그에 맞춰 설정해도 됩니다.
3. 길이를 직접 지정하는 대신 `--max-model-len auto`를 사용하세요. 메모리가 충분하면 모델이 지원하는 전체 컨텍스트 길이를 유지하고, 부족하면 메모리에 맞는 최대 길이를 자동으로 선택합니다. 길이가 줄어들면 새 한도를 초과하는 요청은 거부되므로 시작 로그에 `--max-model-len auto reduced max_model_len`이 표시되는지 확인하세요.

서버가 시작되면 로그에서 `GPU KV cache size: ... tokens, Maximum concurrency for ... tokens per request: ...x`를 찾으세요. 표시된 길이의 요청을 KV 캐시에 동시에 몇 개까지 담을 수 있는지 확인할 수 있습니다.

`No available memory for the cache blocks` 오류가 발생하면 모델 가중치와 활성값만으로 이미 메모리 한도에 도달한 것입니다.
이 오류가 발생하거나 앞의 단계를 모두 시도해도 서버가 시작되지 않으면 `--gpu-memory-utilization` 값을 높이거나 모델의 메모리 사용량을 줄이세요. 자세한 내용은 [메모리 사용량을 줄이는 방법](../configuration/conserving_memory.md)을 참고하세요.

## 생성 품질이 달라진 경우 {#generation-quality-changed}

v0.8.0에서 샘플링 매개변수의 기본값을 가져오는 방식이 바뀌었습니다(<https://github.com/vllm-project/vllm/pull/12622>).
v0.8.0 이전에는 특정 모델에 맞춰 조정하지 않은 vLLM 자체 기본값을 사용했습니다. v0.8.0부터는 모델 제작자가 제공한 `generation_config.json`에서 기본값을 가져옵니다.

모델 제작자는 대개 자신의 모델에 어떤 샘플링 매개변수 값이 가장 잘 맞는지 알고 있습니다. 따라서 이 변경으로 대부분의 경우 응답 품질이 좋아질 것으로 예상됩니다. 다만 모델 제작자가 제공한 기본값을 사용하면 오히려 성능이 떨어지는 경우도 있습니다.

기본값 변경이 원인인지 확인하려면 온라인 서빙에서는 `--generation-config vllm`을, 오프라인 추론에서는 `generation_config="vllm"`을 지정해 이전 기본값으로 실행해 보세요.
생성 품질이 좋아진다면 vLLM의 기본값을 계속 사용하는 것이 좋습니다. 또한 <https://huggingface.co>에서 모델 제작자에게 `generation_config.json`의 기본값을 조정해 달라고 요청하는 것이 좋습니다.

## 모델이 사용하는 백엔드 확인하기 {#check-which-backends-a-model-runs-on}

vLLM은 모델을 불러온 뒤 각 레이어에서 선택한 어텐션(attention) 백엔드, 선형 레이어용 커널, 전문가 혼합(Mixture of Experts, MoE) 레이어용 커널을 표로 정리해 로그에 기록합니다. 각 백엔드나 커널을 사용하는 레이어도 함께 표시합니다. 이 기능은 기본적으로 켜져 있으며 표는 모델마다 한 번씩 기록됩니다.

```text
Backends selected for Qwen3MoeForCausalLM (Qwen/Qwen3-30B-A3B-FP8):
  layer     | count | backend                                                       | modules
  attention |    48 | FLASHINFER                                                    | model.layers.[0-47].self_attn.attn
  linear    |    50 | unquantized [w=bfloat16]                                      | model.embed_tokens, model.layers.[0-47].mlp.gate, lm_head
  linear    |    96 | DeepGemmFp8BlockLinearKernel                                | model.layers.[0-47].self_attn.{qkv_proj,o_proj}
  moe       |    48 | TrtLlmFp8ExpertsMonolithic [w=float8_e4m3fn, a=float8_e4m3fn] | model.layers.[0-47].mlp.experts.routed_experts
```

각 행은 백엔드 하나에 해당합니다. 왼쪽부터 레이어 유형, 해당 백엔드를 사용하는 레이어 수, 선택한 커널 또는 어텐션 백엔드, 레이어 이름을 표시합니다. 연속된 레이어 인덱스는 범위로 묶어 표시합니다.
양자화하지 않은 선형 레이어는 커널 대신 가중치의 데이터 유형을 표시합니다.
MoE 행에는 커널이 사용하는 가중치와 활성값의 정밀도도 표시됩니다. `a=none`은 활성값을 양자화하지 않았다는 뜻입니다.
라우팅된 전문가(routed expert)와 통합되지 않은 공유 전문가(shared expert)는 선형 레이어이므로 `linear` 행에 표시됩니다.

이 표는 이전에 개별적으로 출력하던 `Using <backend> ...` 및 `Selected <kernel> for ...` 로그를 대체합니다.
개별 메시지는 백엔드나 커널을 선택할 때 검토한 후보 목록과 함께 DEBUG 수준으로 기록됩니다. 이 메시지를 보려면 `VLLM_LOGGING_LEVEL=DEBUG`로 설정하세요.
대체 경로를 선택한 이유나 기존 설정을 재정의한 이유를 설명하는 메시지는 여전히 INFO 또는 WARNING 수준으로 기록됩니다.

가중치를 불러오지 못하면 오류 메시지 직전에 그때까지의 선택 결과가 표로 기록됩니다. 이 경우 표의 첫 줄은 `before loading failed`로 끝나며, MoE 행에는 정밀도 정보 없이 전문가 클래스만 표시됩니다.

전체 모듈 트리를 보려면 `VLLM_LOG_MODEL_INSPECTION=1`로 설정하거나 `LLM.get_model_inspection()`을 호출하세요.

## 로그를 더 자세히 기록하기 {#enable-more-logging}

앞의 방법으로 문제가 해결되지 않으면 vLLM 인스턴스가 실행 도중 특정 단계에서 멈췄을 가능성이 큽니다. 다음 환경 변수를 설정하면 원인을 찾는 데 도움이 됩니다.

- `export VLLM_LOGGING_LEVEL=DEBUG`를 설정하면 더 자세한 로그를 볼 수 있습니다.
- `export VLLM_LOG_STATS_INTERVAL=1.`을 설정하면 통계를 더 자주 기록합니다. 실행 중인 요청과 대기 중인 요청이 각각 얼마나 쌓여 있는지, 캐시 적중(cache hit) 상태가 어떻게 바뀌는지 추적할 수 있습니다.
- `export CUDA_LAUNCH_BLOCKING=1`을 설정하면 어떤 CUDA 커널에서 문제가 발생하는지 확인할 수 있습니다.
- `export NCCL_DEBUG=TRACE`를 설정하면 NCCL 로그를 더 자세히 기록합니다.
- `export VLLM_TRACE_FUNCTION=1`을 설정하면 모든 함수 호출을 로그 파일에 기록합니다. 이 기록을 살펴보면 어느 함수에서 실행이 비정상 종료되거나 멈추는지 확인할 수 있습니다.
  **경고** 이 옵션을 사용하면 토큰 생성에 걸리는 시간이 **100배 넘게** 늘어납니다. 꼭 필요한 경우에만 사용하세요.

데이터 병렬(data parallelism) 처리를 조율하는 DP 코디네이터는 `Received stats for out-of-order step` 진단 메시지를 DEBUG 수준으로 기록합니다.
여러 엔진에서 보낸 통계가 스텝 순서와 다르게 도착할 수 있습니다. 이 메시지만으로 요청이 실패했다고 판단할 수는 없습니다. 자세한 내용을 보려면 `VLLM_LOGGING_LEVEL=DEBUG`로 설정하세요.

## GPU와 CPU 간 동기화 오류 {#gpu-cpu-synchronization-errors}

추론 중에 GPU와 CPU 사이에 예기치 않은 동기화가 발생하는지 확인하려면 vLLM을 시작하기 전에 `VLLM_GPU_SYNC_CHECK=error`로 설정하세요.
모델 워밍업(warmup)이 끝나면 검사가 시작됩니다.
예기치 않은 동기화가 감지되면 다음과 같은 오류가 발생합니다.

```text
RuntimeError: GPU<->CPU sync detected - avoid it or wrap with gpu_sync_allowed()
```

dots.ocr에서는 텐서 병렬(tensor parallelism) 설정이 TP=1 또는 TP=2일 때 이미지 추론을 검사할 수 있습니다.
예를 들어 GPU 두 개를 사용하는 서버를 다음과 같이 시작하세요.

```bash
VLLM_GPU_SYNC_CHECK=error vllm serve rednote-hilab/dots.ocr \
    --trust-remote-code \
    --tensor-parallel-size 2 \
    --max-model-len 4096 \
    --limit-mm-per-prompt '{"image": 1}'
```

서버가 준비되면 이미지가 포함된 요청을 보내 비전 인코더(vision encoder)도 검사하세요.
텍스트만 포함된 요청으로는 모델의 이 부분이 실행되지 않습니다.
이미지 요청 예제는 [온라인 서빙](../features/multimodal_inputs.md#online-serving)을 참고하세요.
이 서버를 사용할 때는 요청의 `model`을 `rednote-hilab/dots.ocr`로 설정하세요.
GPU 하나를 사용하는 환경을 검사하려면 `--tensor-parallel-size 1`을 지정하세요.

이 오류로 요청이 실패하면 버그를 보고할 때 오류가 발생하기까지의 전체 호출 기록(traceback), 사용한 모델의 리비전(revision), GPU 유형, 인코더의 어텐션 백엔드를 함께 알려 주세요.
백엔드는 시작 로그의 `Using ... for MMEncoderAttention`에서 확인할 수 있습니다.

## 중단점 {#breakpoints}

vLLM 코드가 하위 프로세스에서 실행되면 기본 `pdb`로 설정한 중단점(breakpoint)이 작동하지 않을 수 있습니다. 이때 다음과 같은 오류가 발생할 수 있습니다.

``` text
  File "/usr/local/uv/cpython-3.12.11-linux-x86_64-gnu/lib/python3.12/bdb.py", line 100, in trace_dispatch
    return self.dispatch_line(frame)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/uv/cpython-3.12.11-linux-x86_64-gnu/lib/python3.12/bdb.py", line 125, in dispatch_line
    if self.quitting: raise BdbQuit
                      ^^^^^^^^^^^^^
bdb.BdbQuit
```

한 가지 해결 방법은 [forked-pdb](https://github.com/Lightning-AI/forked-pdb)를 사용하는 것입니다. `pip install fpdb`로 설치한 다음 아래와 같이 중단점을 설정하세요.

``` python
__import__('fpdb').ForkedPdb().set_trace()
```

또 다른 방법은 `VLLM_ENABLE_V1_MULTIPROCESSING` 환경 변수로 멀티프로세싱(multiprocessing)을 끄는 것입니다.
이렇게 하면 스케줄러가 같은 프로세스에서 실행되므로 기본 `pdb` 중단점을 사용할 수 있습니다.

``` python
import os
os.environ["VLLM_ENABLE_V1_MULTIPROCESSING"] = "0"
```

## 네트워크 설정이 잘못된 경우 {#incorrect-network-setup}

네트워크 구성이 복잡하면 vLLM 인스턴스가 올바른 IP 주소를 찾지 못할 수 있습니다.
로그에서 `DEBUG 06-10 21:32:17 parallel_state.py:88] world_size=8 rank=0 local_rank=0 distributed_init_method=tcp://xxx.xxx.xxx.xxx:54641 backend=nccl`과 같은 항목을 찾아 IP 주소가 올바른지 확인하세요.
주소가 잘못되었다면 `export VLLM_HOST_IP=<your_ip_address>`로 올바른 IP 주소를 직접 지정하세요.

해당 IP 주소에 사용할 네트워크 인터페이스를 지정하려면 `export NCCL_SOCKET_IFNAME=<your_network_interface>`와 `export GLOO_SOCKET_IFNAME=<your_network_interface>`도 설정해야 할 수 있습니다.

## `self.graph.replay()` 근처에서 발생하는 오류 {#error-near-selfgraphreplay}

vLLM이 비정상 종료되고 오류 추적 기록이 `vllm/worker/model_runner.py`의 `self.graph.replay()` 호출 부근을 가리킨다면 CUDA 그래프(CUDAGraph) 안에서 CUDA 오류가 발생한 것입니다.
파일 경로와 호출 이름은 버전에 따라 다릅니다. 이 문서의 기준 버전에서는 `vllm/compilation/cuda_graph.py`에서 `entry.cudagraph.replay()`를 호출합니다.
원인이 된 CUDA 연산을 정확히 찾으려면 명령줄에 `--enforce-eager`를 추가하거나 [LLM][vllm.LLM] 인스턴스를 만들 때 `enforce_eager=True`를 지정하세요. 이렇게 하면 CUDAGraph 최적화가 비활성화되어 오류를 일으킨 연산을 따로 확인할 수 있습니다.

## 하드웨어 또는 드라이버 문제 {#incorrect-hardwaredriver}

GPU나 CPU를 사용하는 분산 통신에 문제가 있다면 아래 Python 스크립트로 통신 상태를 점검하세요. 아래 실행 예제에서는 스크립트를 `test.py`라는 이름으로 저장했다고 가정합니다.

??? code "코드"

    ```python
    # Test PyTorch NCCL
    import torch
    import torch.distributed as dist
    dist.init_process_group(backend="nccl")
    local_rank = dist.get_rank() % torch.accelerator.device_count()
    torch.accelerator.set_device_index(local_rank)
    data = torch.FloatTensor([1,] * 128).to("cuda")
    dist.all_reduce(data, op=dist.ReduceOp.SUM)
    torch.accelerator.synchronize()
    value = data.mean().item()
    world_size = dist.get_world_size()
    assert value == world_size, f"Expected {world_size}, got {value}"

    print("PyTorch NCCL is successful!")

    # Test PyTorch GLOO
    gloo_group = dist.new_group(ranks=list(range(world_size)), backend="gloo")
    cpu_data = torch.FloatTensor([1,] * 128)
    dist.all_reduce(cpu_data, op=dist.ReduceOp.SUM, group=gloo_group)
    value = cpu_data.mean().item()
    assert value == world_size, f"Expected {world_size}, got {value}"

    print("PyTorch GLOO is successful!")

    if world_size <= 1:
        exit()

    # Test vLLM NCCL, with cuda graph
    from vllm.distributed.device_communicators.pynccl import PyNcclCommunicator

    pynccl = PyNcclCommunicator(group=gloo_group, device=local_rank)
    # pynccl is enabled by default for 0.6.5+,
    # but for 0.6.4 and below, we need to enable it manually.
    # keep the code for backward compatibility when because people
    # prefer to read the latest documentation.
    pynccl.disabled = False

    s = torch.cuda.Stream()
    with torch.cuda.stream(s):
        data.fill_(1)
        out = pynccl.all_reduce(data, stream=s)
        value = out.mean().item()
        assert value == world_size, f"Expected {world_size}, got {value}"

    print("vLLM NCCL is successful!")

    g = torch.cuda.CUDAGraph()
    with torch.cuda.graph(cuda_graph=g, stream=s):
        out = pynccl.all_reduce(data, stream=torch.cuda.current_stream())

    data.fill_(1)
    g.replay()
    torch.cuda.current_stream().synchronize()
    value = out.mean().item()
    assert value == world_size, f"Expected {world_size}, got {value}"

    print("vLLM NCCL with cuda graph is successful!")

    dist.destroy_process_group(gloo_group)
    dist.destroy_process_group()
    ```

단일 노드에서 테스트할 때는 `--nproc-per-node`를 사용할 GPU 수에 맞춰 설정하세요.

```bash
NCCL_DEBUG=TRACE torchrun --nproc-per-node=<number-of-GPUs> test.py
```

여러 노드에서 테스트할 때는 환경에 맞게 `--nproc-per-node`와 `--nnodes`를 조정하세요.
`MASTER_ADDR`에는 모든 노드에서 접근할 수 있는 마스터 노드의 IP 주소와 포트(예를 들어 `10.0.0.1:29400`)를 지정하세요. 아래 명령을 실행하기 전에 각 노드의 번호도 설정해야 합니다.

```bash
NCCL_DEBUG=TRACE torchrun --nnodes 2 \
    --nproc-per-node=2 \
    --rdzv_backend=static \
    --rdzv_endpoint=$MASTER_ADDR \
    --node-rank $NODE_RANK test.py
```

`MASTER_ADDR`에는 모든 노드에서 접근할 수 있는 마스터 노드의 IP 주소와 포트(예를 들어 `10.0.0.1:29400`)를 지정하세요.
`NODE_RANK`는 마스터 노드에서 `0`으로, 워커 노드에서 `1`, `2`와 같이 순서대로 설정하세요.
`--nproc-per-node`와 `--nnodes`는 환경에 맞게 조정하세요.

!!! note "참고"
    이 예제에서는 `--rdzv_backend=static`을 사용합니다. 여러 노드에서 `c10d`를 사용하면 DNS 이름 확인 오류로 인해 `c10d` 랑데부(rendezvous) 백엔드가 연결을 설정하지 못할 수 있기 때문입니다([pytorch/pytorch#85300](https://github.com/pytorch/pytorch/issues/85300) 참고).
    `static` 백엔드는 각 노드에 고유한 번호인 랭크(rank)를 직접 지정하므로 이 문제를 피할 수 있습니다.

각 검사를 통과하면 검사 이름과 함께 성공 메시지가 표시됩니다. 예를 들어 첫 번째 검사를 통과하면 `PyTorch NCCL is successful!`이 출력됩니다.

테스트 스크립트가 응답하지 않거나 비정상 종료된다면 대개 하드웨어나 드라이버에 문제가 있는 것입니다. 시스템 관리자나 하드웨어 공급업체에 문의해 도움을 받으세요.
일부 NCCL 환경 변수를 조정해 문제가 해결되는지 확인하는 방법도 있습니다. 예를 들어 `export NCCL_P2P_DISABLE=1`을 실행해 볼 수 있습니다. 자세한 내용은 [NCCL 환경 변수 문서](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/env.html)를 참고하세요.
이러한 환경 변수는 시스템 성능에 영향을 줄 수 있으므로 임시 해결책으로만 사용하세요. 가장 좋은 방법은 테스트 스크립트가 정상적으로 실행되도록 하드웨어나 드라이버 문제를 해결하는 것입니다.

## Python 멀티프로세싱 {#python-multiprocessing}

### `RuntimeError` 예외 {#runtimeerror-exception}

멀티프로세싱을 사용할 때 로그에 다음과 같은 경고가 표시될 수 있습니다.

```console
WARNING 12-11 14:50:37 multiproc_worker_utils.py:281] CUDA was previously
    initialized. We must use the `spawn` multiprocessing start method. Setting
    VLLM_WORKER_MULTIPROC_METHOD to 'spawn'. See
    https://docs.vllm.ai/en/latest/usage/troubleshooting.html#python-multiprocessing
    for more information.
```

또는 Python에서 다음과 같은 오류가 발생할 수 있습니다.

??? console "로그"

    ```console
    RuntimeError:
            An attempt has been made to start a new process before the
            current process has finished its bootstrapping phase.

            This probably means that you are not using fork to start your
            child processes and you have forgotten to use the proper idiom
            in the main module:

                if __name__ == '__main__':
                    freeze_support()
                    ...

            The "freeze_support()" line can be omitted if the program
            is not going to be frozen to produce an executable.

            To fix this issue, refer to the "Safe importing of main module"
            section in https://docs.python.org/3/library/multiprocessing.html
    ```

위 경고나 오류가 나타나면 `vllm`을 사용하는 코드를 `if __name__ == '__main__':` 블록 안으로 옮겨야 합니다. 이렇게 하면 하위 프로세스가 모듈을 불러올 때 해당 코드가 다시 실행되지 않습니다. 예를 들어 다음 코드를 살펴보세요.

```python
import vllm

llm = vllm.LLM(...)
```

다음과 같이 수정하세요.

```python
if __name__ == '__main__':
    import vllm

    llm = vllm.LLM(...)
```

## `torch.compile` 오류 {#torchcompile-error}

vLLM은 모델 성능을 최적화할 때 `torch.compile`에 크게 의존합니다. 따라서 `torch.compile` 기능과 `triton` 라이브러리가 모두 필요합니다.
기본적으로 vLLM은 `torch.compile`을 사용해 모델의 [일부 함수를 최적화합니다](https://github.com/vllm-project/vllm/pull/10406).
vLLM을 실행하기 전에 다음 스크립트로 `torch.compile`이 정상적으로 작동하는지 확인할 수 있습니다.

??? code "코드"

    ```python
    import torch

    @torch.compile
    def f(x):
        # a simple function to test torch.compile
        x = x + 1
        x = x * 2
        x = x.sin()
        return x

    x = torch.randn(4, 4).cuda()
    print(f(x))
    ```

스크립트를 실행할 때 `torch/_inductor` 디렉터리의 코드에서 오류가 발생한다면 대개 별도로 설정한 `triton` 라이브러리가 현재 사용 중인 PyTorch 버전과 호환되지 않기 때문입니다. 관련 사례는 <https://github.com/vllm-project/vllm/issues/12219>에서 확인할 수 있습니다.

## 모델 검사 실패 {#model-failed-to-be-inspected}

다음과 같은 오류가 발생할 수 있습니다.

```text
  File "vllm/model_executor/models/registry.py", line xxx, in _raise_for_unsupported
    raise ValueError(
ValueError: Model architectures ['<arch>'] failed to be inspected. Please check the logs for more details.
```

이 오류는 vLLM이 모델 파일을 Python 모듈로 불러오지 못했다는 뜻입니다.
일반적으로 필요한 의존성이 누락되었거나 vLLM 빌드에 오래된 바이너리 파일이 포함되어 있을 때 발생합니다.
로그를 꼼꼼히 살펴보고 오류의 근본 원인을 확인하세요.

## 모델이 지원되지 않는다는 오류가 발생하는 경우 {#model-not-supported}

모델을 불러올 때 다음과 같은 오류가 발생할 수 있습니다.

```text
Traceback (most recent call last):
...
  File "vllm/model_executor/models/registry.py", line xxx, in inspect_model_cls
    for arch in architectures:
TypeError: 'NoneType' object is not iterable
```

또는 다음과 같은 오류가 표시될 수 있습니다.

```text
  File "vllm/model_executor/models/registry.py", line xxx, in _raise_for_unsupported
    raise ValueError(
ValueError: Model architectures ['<arch>'] are not supported for now. Supported architectures: [...]
```

사용 중인 모델이 [지원 모델 목록](../models/supported_models.md)에 분명히 있는데도 이런 오류가 발생한다면, vLLM이 해당 모델에 사용할 구현을 결정하는 과정(model resolution)에 문제가 있을 수 있습니다.
이 경우 [모델 구현 지정 방법](../configuration/model_resolution.md)에 따라 해당 모델에 사용할 vLLM 구현을 명시적으로 지정하세요.

## 장치 유형을 확인할 수 없는 경우 {#failed-to-infer-device-type}

`RuntimeError: Failed to infer device type`과 같은 오류는 vLLM이 실행 환경에서 장치 유형을 자동으로 파악하지 못했다는 뜻입니다.
[관련 코드](../../vllm/platforms/__init__.py)에서 vLLM이 장치 유형을 판별하는 방식과 예상대로 작동하지 않는 이유를 확인할 수 있습니다.
[이 변경 사항](https://github.com/vllm-project/vllm/pull/14195)이 반영된 버전에서는 `VLLM_LOGGING_LEVEL=DEBUG`로 설정하면 장치 유형을 판별할 때의 상세 로그도 볼 수 있습니다.

## `ncclCommInitRank`에서 처리되지 않은 NCCL 시스템 오류 {#nccl-error-unhandled-system-error-during-ncclcomminitrank}

여러 노드에서 GPUDirect RDMA로 분산 서빙을 할 때 `ncclCommInitRank` 실행 중 오류가 발생할 수 있습니다.
`NCCL_DEBUG=INFO`를 설정해도 다음과 같이 오류 메시지에서 원인이 명확히 드러나지 않을 수 있습니다.

```text
Error executing method 'init_device'. This might cause deadlock in distributed execution.
Traceback (most recent call last):
...
   File "/usr/local/lib/python3.12/dist-packages/vllm/distributed/device_communicators/pynccl.py", line 99, in __init__
     self.comm: ncclComm_t = self.nccl.ncclCommInitRank(
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
   File "/usr/local/lib/python3.12/dist-packages/vllm/distributed/device_communicators/pynccl_wrapper.py", line 277, in ncclCommInitRank
     self.NCCL_CHECK(self._funcs["ncclCommInitRank"](ctypes.byref(comm),
   File "/usr/local/lib/python3.12/dist-packages/vllm/distributed/device_communicators/pynccl_wrapper.py", line 256, in NCCL_CHECK
     raise RuntimeError(f"NCCL error: {error_str}")
 RuntimeError: NCCL error: unhandled system error (run with NCCL_DEBUG=INFO for details)
...
```

이 오류는 vLLM이 NCCL 통신 객체(communicator)를 초기화하지 못했다는 뜻입니다.
Linux의 `IPC_LOCK` 권한(capability)이 없거나 `/dev/shm`이 마운트되지 않은 경우에 발생할 수 있습니다.
GPUDirect RDMA에 맞게 환경을 설정하는 방법은 [GPUDirect RDMA 활성화](../serving/parallelism_scaling.md#enabling-gpudirect-rdma)를 참고하세요.

## CUDA PTX를 컴파일한 툴체인(toolchain)을 지원하지 않는 경우 {#cuda-error-the-provided-ptx-was-compiled-with-an-unsupported-toolchain}

`RuntimeError: CUDA error: the provided PTX was compiled with an unsupported toolchain`과 같은 오류는 vLLM 휠(wheel)에 포함된 CUDA PTX가 현재 시스템에서 지원하지 않는 툴체인으로 컴파일됐다는 뜻입니다.
`RuntimeError: The NVIDIA driver on your system is too old` 오류가 발생한 경우에도 이 절의 해결 방법을 적용할 수 있습니다.

vLLM은 특정 버전의 CUDA Toolkit으로 컴파일한 휠을 배포합니다. 이렇게 컴파일한 코드는 이전 버전의 CUDA 드라이버에서 실행되지 않을 수 있습니다.
자세한 내용은 [CUDA 호환성](https://docs.nvidia.com/deploy/cuda-compatibility/)을 참고하세요. **아래 호환성 기능은 일부 전문가용 및 데이터센터용 NVIDIA GPU에서만 지원됩니다.**

vLLM 공식 Docker 이미지를 사용한다면 `-e VLLM_ENABLE_CUDA_COMPATIBILITY=1`을 `docker run` 명령어에 추가해 문제를 해결할 수 있습니다.
이렇게 하면 이미지에 미리 설치된 CUDA 전방 호환성(forward compatibility) 라이브러리가 활성화됩니다.

Docker 외부에서 vLLM을 실행한다면 [CUDA 저장소](https://docs.nvidia.com/cuda/cuda-installation-guide-linux/)를 활성화한 상태에서 패키지 관리자로 `cuda-compat` 패키지를 설치하세요.
예를 들어 Ubuntu에서는 `sudo apt-get install cuda-compat-12-9`를 실행한 다음 `export VLLM_ENABLE_CUDA_COMPATIBILITY=1`과 `export VLLM_CUDA_COMPATIBILITY_PATH="/usr/local/cuda-12.9/compat"`로 환경 변수를 설정할 수 있습니다.

Conda에서는 `conda-forge::cuda-compat` 패키지를 설치할 수 있습니다. 예를 들어 `conda install -c conda-forge cuda-compat=12.9`를 실행하세요.
그런 다음 Conda 환경을 활성화하고 `export VLLM_ENABLE_CUDA_COMPATIBILITY=1`과 `export VLLM_CUDA_COMPATIBILITY_PATH="${CONDA_PREFIX}/cuda-compat"`로 환경 변수를 설정하세요.

다음과 같이 vLLM을 통해 CUDA를 초기화하는 간단한 Python 스크립트를 실행하면 설정이 제대로 작동하는지 확인할 수 있습니다.

```bash
export VLLM_ENABLE_CUDA_COMPATIBILITY=1
export VLLM_CUDA_COMPATIBILITY_PATH="/usr/local/cuda-12.9/compat"

python3 - << 'EOF'
import vllm
import torch

print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device count: {torch.accelerator.device_count()}")
EOF
```

여기서는 CUDA 12.9를 예로 들었습니다. vLLM의 기본 CUDA 버전이 올라가면 그에 맞춰 더 최신 버전의 cuda-compat 패키지를 설치해야 할 수도 있습니다.

## ptxas가 'gpu-name' 옵션의 'sm_110a' 값을 인식하지 못하는 경우 {#ptxas-fatal-value-sm_110a-is-not-defined-for-option-gpu-name}

CUDA 13에서 Triton 커널을 사용하면 다음과 같이 `ptxas fatal: Value 'sm_110a' is not defined for option 'gpu-name'` 오류가 발생할 수 있습니다.

```text
(EngineCore_0 pid=9492) triton.runtime.errors.PTXASError: PTXAS error: Internal Triton PTX codegen error
(EngineCore_0 pid=9492) `ptxas` stderr:
(EngineCore_0 pid=9492) ptxas fatal   : Value 'sm_110a' is not defined for option 'gpu-name'
(EngineCore_0 pid=9492) 
(EngineCore_0 pid=9492) Repro command: /home/jetson/.venv/lib/python3.12/site-packages/triton/backends/nvidia/bin/ptxas -lineinfo -v --gpu-name=sm_110a /tmp/tmp95oy_b9d.ptx -o /tmp/tmp95oy_b9d.ptx.o
(EngineCore_0 pid=9492) 
    outputs = self.engine_core.get_output()
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/jetson/.venv/lib/python3.12/site-packages/vllm/v1/engine/core_client.py", line 668, in get_output
    raise self._format_exception(outputs) from None
vllm.v1.engine.exceptions.EngineDeadError: EngineCore encountered an issue. See stack trace (above) for the root cause.
```

이 오류는 Triton에 포함된 ptxas가 사용 중인 장치와 호환되지 않는다는 뜻입니다.
CUDA Toolkit의 ptxas를 사용하도록 `TRITON_PTXAS_PATH` 환경 변수를 다음과 같이 직접 설정해야 합니다.

```shell
export CUDA_HOME=/usr/local/cuda
export TRITON_PTXAS_PATH="${CUDA_HOME}/bin/ptxas"
export PATH="${CUDA_HOME}/bin:$PATH"
```

## 알려진 문제 {#known-issues}

- `v0.5.2`, `v0.5.3`, `v0.5.3.post1`에서는 [zmq 버그](https://github.com/zeromq/pyzmq/issues/2000)로 인해 시스템 구성에 따라 vLLM이 간헐적으로 응답하지 않을 수 있습니다.
  `vllm`을 최신 버전으로 업그레이드하면 [이 문제를 해결한 변경 사항](https://github.com/vllm-project/vllm/pull/6759)이 적용됩니다.
- 이전 버전의 NCCL에서 발생하는 [메모리 오버헤드 문제](https://github.com/NVIDIA/nccl/issues/1234)를 해결하기 위해 vLLM `>= 0.4.3, <= 0.10.1.1`에서는 환경 변수를 `NCCL_CUMEM_ENABLE=0`으로 설정했습니다.
  당시에는 vLLM에 연결하는 외부 프로세스에서도 멈춤이나 비정상 종료를 방지하려면 이 변수를 설정해야 했습니다.
  NCCL 2.22.3에서 원인이 된 버그가 수정되어, 이후 vLLM 버전에서는 NCCL의 성능 최적화 기능을 사용할 수 있도록 이 설정을 제거했습니다.
- NVLink가 없는 시스템 등 일부 PCIe 시스템에서 `transport/shm.cc:590 NCCL WARN Cuda failure 217 'peer access is not supported between these two devices'`와 같은 오류가 발생하면 드라이버 버그가 원인일 가능성이 큽니다.
  자세한 내용은 [관련 이슈](https://github.com/NVIDIA/nccl/issues/1838)를 참고하세요. 이 경우 `NCCL_CUMEM_HOST_ENABLE=0`으로 설정해 해당 기능을 비활성화하거나 드라이버를 최신 버전으로 업그레이드해 보세요.
- 여러 GPU를 사용하는 CUDA 환경에서 `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`로 설정하고 NCCL `< 2.32.3`을 사용하면 CUDA 그래프 버퍼를 등록할 때(`NCCL_GRAPH_REGISTER=1`) 문제가 발생할 수 있습니다.
  가상 메모리 관리(VMM) 기능으로 할당한 메모리가 여러 세그먼트에 걸쳐 있으면 서로 다른 영역을 같은 메모리 영역으로 잘못 인식할 수 있습니다([NVIDIA/nccl#2362](https://github.com/NVIDIA/nccl/pull/2362)).
  이로 인해 `Warp Illegal Address` 오류가 발생하거나 아무런 오류 메시지 없이 출력이 손상될 수 있습니다.
  NCCL을 `>= 2.32.3`으로 업그레이드하세요. 공식 Docker 이미지는 이 조건을 충족하는 버전으로 고정되어 있습니다. 또는 `expandable_segments:True` 설정을 해제하거나 `NCCL_GRAPH_REGISTER=0`으로 설정하세요.
