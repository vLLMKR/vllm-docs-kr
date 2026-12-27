# 운영 환경 지표 {#production-metrics}

<!-- upstream-blob: 85b00875135bfdc5cf468e5ee185849a94ec6992 -->

vLLM은 시스템 상태를 모니터링할 수 있도록 다양한 지표를 제공합니다.
vLLM의 OpenAI 호환 API 서버에서 `/metrics` 엔드포인트를 통해 이 지표들을 조회할 수 있습니다.

Python이나 [Docker](../deployment/docker.md)로 서버를 시작하세요.

```bash
vllm serve unsloth/Llama-3.2-1B-Instruct
```

그런 다음 엔드포인트를 조회해 서버의 최신 지표를 확인하세요.

??? console "출력"

    ```console
    $ curl http://0.0.0.0:8000/metrics

    # HELP vllm:iteration_tokens_total Histogram of number of tokens per engine_step.
    # TYPE vllm:iteration_tokens_total histogram
    vllm:iteration_tokens_total_sum{model_name="unsloth/Llama-3.2-1B-Instruct"} 0.0
    vllm:iteration_tokens_total_bucket{le="1.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="8.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="16.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="32.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="64.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="128.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="256.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    vllm:iteration_tokens_total_bucket{le="512.0",model_name="unsloth/Llama-3.2-1B-Instruct"} 3.0
    ...
    ```

vLLM이 제공하는 지표는 다음과 같습니다. 아래 표에서 **Counter**는 누적값, **Gauge**는 현재 값, **Histogram**은 측정값의 분포를 나타냅니다.

## 일반 지표 {#general-metrics}

--8<-- "gen:metrics-general"

## 추측 디코딩 지표 {#speculative-decoding-metrics}

--8<-- "gen:metrics-spec-decode"

## NIXL KV 커넥터 지표 {#nixl-kv-connector-metrics}

--8<-- "gen:metrics-nixl"

## HiSparse KV 커넥터 지표 {#hisparse-kv-connector-metrics}

`hisparse_config.auto_total_host_mem_gib`를 설정하거나 `HiSparseConnector`를 명시적으로 지정해 HiSparse를 활성화하면 다음 지표를 조회할 수 있습니다.
텐서 병렬(tensor parallelism) 처리에 참여하는 모든 프로세스(랭크)는 하나의 호스트 메모리 풀을 공유합니다. 스케줄러는 엔진 스텝마다 한 번씩 이 메모리 풀의 현재 상태를 나타내는 게이지(gauge) 값을 보고합니다.
캐시된 블록이라도 필요할 때 회수할 수 있으면 여유 블록으로 계산합니다.
`--kv-cache-metrics`를 활성화하면 `vllm:hisparse_host_block_*_seconds` 히스토그램은 호스트 메모리 풀에서 블록이 할당된 뒤 회수될 때까지의 시간, 회수 직전의 유휴 시간, 같은 블록에 다시 접근하기까지의 시간을 표본으로 수집합니다.
디바이스의 `vllm:kv_block_*_seconds` 히스토그램도 같은 방식으로 측정하지만 GPU 메모리 풀만 대상으로 합니다.

--8<-- "gen:metrics-hisparse"

## Simple CPU Offload 커넥터 지표 {#simple-cpu-offload-connector-metrics}

KV 커넥터로 `SimpleCPUOffloadConnector`를 설정하면 다음 지표를 조회할 수 있습니다.
예를 들어 `--kv-transfer-config='{"kv_connector":
"SimpleCPUOffloadConnector", "kv_role": "kv_both", "kv_connector_extra_config":
{"kv_offload_backend": "disk", "disk_path": "/mnt/nvme/kv"}}'`와 같이 설정합니다.
이 지표들은 엔진 스텝마다 한 번씩 갱신됩니다.

지표를 해석할 때는 다음 사항에 유의하세요.

- 저장이 ‘완료’되었다는 것은 운영체제의 쓰기 시스템 호출이 반환되었다는 뜻입니다. `fsync`를 호출했을 때처럼 데이터가 디스크에 영구적으로 기록되었다고 **보장할 수는 없습니다**.
  디스크 백엔드의 파일은 프로세스가 실행되는 동안만 사용하는 임시 파일입니다. 프로세스를 시작할 때는 같은 경로에 남아 있는 기존 파일을 제거하고, 종료할 때는 사용하던 임시 파일을 디렉터리에서 제거합니다(unlink).
- 즉시 저장 모드(eager)에서는 스케줄러가 토큰 구간의 경계에서 기록한 모델 상태를 블록 단위로 커넥터에 전달합니다.
  `save_outcomes_total`은 커넥터가 각 블록의 저장을 허용했는지, 건너뛰었는지, 거부했는지에 따라 횟수를 집계합니다.
  저장을 허용한 블록은 실제 저장이 끝나기 전에도 집계됩니다.
  지연 저장 모드(lazy)의 저장 시도는 결과별로 분류하지 않습니다.
- `used_blocks`는 데이터 전송이나 캐시 적중으로 사용 중이어서 현재 회수할 수 없는 블록 수를 나타냅니다.
  데이터가 캐시에 남아 있어도 필요할 때 비워서 다시 사용할 수 있는 블록은 제외합니다. 블록 사용률은 `used_blocks`를 `simple_kv_offload_info`의 `capacity_blocks` 레이블 값으로 나누어 계산합니다.
- 카운터와 게이지의 값은 엔진 스텝마다 갱신됩니다. 스케줄러 프로세스가 제공하는 이 지표들은 엔진 전체의 논리적 블록 수를 나타냅니다.
  개별 텐서 병렬 워커의 측정값을 합산한 것으로 해석해서는 안 됩니다.

--8<-- "gen:metrics-simple-kv-offload"

## 오프로딩 커넥터 지표 {#offloading-connector-metrics}

`OffloadingConnector`의 지표(`vllm:kv_offload_*`)는 KV 오프로딩(KV offloading) 가이드의 다음 항목에서 확인할 수 있습니다.

- [전송 및 조회](../features/kv_offloading_usage.md#transfer-and-lookup-metrics)
- [CPU 캐시 점유율](../features/kv_offloading_usage.md#cpu-cache-occupancy-metrics)
- [CPU 캐시 청크 회수](../features/kv_offloading_usage.md#cpu-chunk-eviction-metrics)
- [KV 힌트 작업](../features/kv_offloading_usage.md#kv-hint-action-metrics) 및 [대상 키](../features/kv_offloading_usage.md#kv-hint-key-metrics)
- [계층형 오프로딩](../features/kv_offloading_usage.md#tiering-metrics)
- [KV 캐시 조회 및 저장 준비 상태](../features/kv_offloading_usage.md#readiness-metrics)
- [설정 정보](../features/kv_offloading_usage.md#info-metric-labels)

## 모델 FLOPs 활용률(MFU) 성능 지표 {#model-flops-utilization-mfu-performance-metrics}

`--enable-mfu-metrics`를 활성화하면 다음 지표를 조회할 수 있습니다.

--8<-- "gen:metrics-mfu"

## 히스토그램 버킷 직접 설정하기 {#custom-histogram-buckets}

코어 엔진의 히스토그램(histogram)에는 일반적인 서빙 워크로드에 맞춘 버킷(bucket) 경계값이 기본으로 설정되어 있습니다.
`--custom-histogram-buckets` 옵션으로 하나 이상의 *버킷 그룹*에 경계값을 지정하면 해당 그룹의 기본 경계값 목록 전체가 새 목록으로 바뀝니다.
이 설정은 아래 표에 있는 히스토그램에만 적용되며, NIXL 커넥터 지표 등 다른 하위 시스템에서 관리하는 히스토그램에는 영향을 주지 않습니다.
예를 들어 요청 처리 단계별 히스토그램의 기본 경계값 중 가장 작은 값은 0.3초입니다.
300ms보다 짧은 지연 시간을 서비스 수준 목표(SLO)로 설정한 경우, 목표 달성 여부를 확인하려면 다음과 같이 버킷 경계값을 세분화하세요.

```bash
vllm serve Qwen/Qwen3-0.6B \
    --custom-histogram-buckets '{"request_latency": [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 5.0, 30.0]}'
```

각 그룹의 키에 경계값 목록을 지정하면 해당 그룹에 속한 히스토그램에 일괄 적용됩니다.

| 그룹 키 | 히스토그램 |
| --- | --- |
| `request_latency` | `vllm:e2e_request_latency_seconds`, `vllm:request_queue_time_seconds`, `vllm:request_inference_time_seconds`, `vllm:request_prefill_time_seconds`, `vllm:request_decode_time_seconds` |
| `time_to_first_token` | `vllm:time_to_first_token_seconds` |
| `inter_token_latency` | `vllm:inter_token_latency_seconds`, `vllm:request_time_per_output_token_seconds` |
| `iteration_tokens` | `vllm:iteration_tokens_total`, `vllm:cudagraph_step_tokens` |
| `request_params_n` | `vllm:request_params_n` |
| `request_num_preemptions` | `vllm:request_num_preemptions` |
| `request_tokens` | `vllm:request_prompt_tokens`, `vllm:request_generation_tokens`, `vllm:request_max_num_generation_tokens`, `vllm:request_params_max_tokens`, `vllm:request_prefill_kv_computed_tokens` |
| `kv_cache_residency` | `vllm:kv_block_lifetime_seconds`, `vllm:kv_block_idle_before_evict_seconds`, `vllm:kv_block_reuse_gap_seconds` |

버킷 경계값은 모두 0보다 큰 유한한 값이어야 하며, 중복 없이 오름차순으로 지정해야 합니다.
지원하지 않는 그룹 키를 지정하면 서버 시작 시 오류가 발생합니다. 별도로 설정하지 않은 그룹에는 기본 경계값이 적용됩니다.
`request_tokens`의 기본 경계값은 일반적으로 `--max-model-len` 값을 기준으로 자동 계산됩니다. 경계값을 직접 지정하면 자동으로 계산된 경계값 목록 전체가 사용자가 지정한 목록으로 대체됩니다.
`kv_cache_residency` 그룹에 지정한 경계값은 `--kv-cache-metrics` 옵션을 활성화했을 때만 적용됩니다.

!!! warning "버킷 수에 따른 시계열 증가"
    버킷 경계값을 하나 추가하면 지표별로 모델과 엔진 인덱스의 각 레이블 조합에 시계열이 하나씩 추가됩니다. 데이터 병렬 배포에서는 병렬도에 비례해 레이블 조합 수가 늘어납니다.
    버킷 목록이 길면 Prometheus에 필요한 저장 공간과 수집할 데이터의 양이 늘고 쿼리 비용도 커집니다.
    경계값 목록은 짧게 유지하고, 실제로 모니터링하는 그룹에만 경계값을 직접 지정하세요.

## 지표 사용 중단 정책 {#deprecation-policy}

`X.Y` 버전에서 사용 중단 예정으로 지정된 지표는 `X.Y+1` 버전에서 기본적으로 숨겨집니다.
이때는 `--show-hidden-metrics-for-version=X.Y` 옵션으로 다시 표시할 수 있습니다. `X.Y+2` 버전에서는 해당 지표가 삭제됩니다.

현재 사용 중단 예정인 지표는 다음과 같습니다.

- 계층형 KV 오프로딩 지표인 `vllm:kv_offload_tiering_lookup_sync_delay_seconds`는 v0.36.0에서 사용 중단 예정으로 지정되었습니다.
  키당 평균 블로킹 조회 시간을 구하려면 `vllm:kv_offload_tiering_lookup_sync_time_seconds` 값을
  `vllm:kv_offload_tiering_lookup_keys_queried` 값으로 나누세요. 두 지표 모두 계층별로 레이블이 지정되어 있으므로 같은 계층의 값을 사용하세요.
