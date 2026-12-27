# 사용 통계 수집 {#usage-stats-collection}

<!-- upstream-blob: 6225478d52d00e45a9b3c96b3287afd0af61a983 -->

vLLM은 기본적으로 사용 통계를 익명으로 수집합니다. 개발팀은 이 통계로 어떤 하드웨어와 모델 구성이 많이 쓰이는지 파악하고, 사용자가 가장 자주 실행하는 작업을 중심으로 개발 우선순위를 정합니다.
수집 항목은 공개되어 있으며 민감한 정보는 포함되지 않습니다.

수집한 데이터 중 일부는 정제하고 집계한 뒤 커뮤니티에서 활용할 수 있도록 공개할 예정입니다. 실제 공개 사례는 [2024년 사용 통계 보고서](https://2024.vllm.ai)에서 확인할 수 있습니다.

## 어떤 데이터를 수집하나요? {#what-data-is-collected}

최신 버전의 vLLM에서 수집하는 항목은 [vllm/usage/usage_lib.py](../../vllm/usage/usage_lib.py)에서 확인할 수 있습니다.

다음은 v0.4.0 기준으로 수집하는 데이터의 예시입니다.

??? console "출력"

    ```json
    {
      "uuid": "fbe880e9-084d-4cab-a395-8984c50f1109",
      "provider": "GCP",
      "num_cpu": 24,
      "cpu_type": "Intel(R) Xeon(R) CPU @ 2.20GHz",
      "cpu_family_model_stepping": "6,85,7",
      "total_memory": 101261135872,
      "architecture": "x86_64",
      "platform": "Linux-5.10.0-28-cloud-amd64-x86_64-with-glibc2.31",
      "gpu_count": 2,
      "gpu_type": "NVIDIA L4",
      "gpu_memory_per_device": 23580639232,
      "model_architecture": "OPTForCausalLM",
      "vllm_version": "0.3.2+cu123",
      "context": "LLM_CLASS",
      "log_time": 1711663373492490000,
      "source": "production",
      "dtype": "torch.float16",
      "tensor_parallel_size": 1,
      "block_size": 16,
      "gpu_memory_utilization": 0.9,
      "quantization": null,
      "kv_cache_dtype": "auto",
      "enable_lora": false,
      "enable_prefix_caching": false,
      "enforce_eager": false,
      "disable_custom_all_reduce": true
    }
    ```

사용 중인 환경에서 어떤 데이터가 수집되었는지 확인하려면 다음 명령으로 사용 통계 파일의 마지막 부분을 살펴보세요.

```bash
tail ~/.config/vllm/usage_stats.json
```

## 사용 통계 수집 끄기 {#opting-out}

사용 통계 수집을 끄려면 아래 세 가지 방법 중 하나만 사용하면 됩니다.
`VLLM_NO_USAGE_STATS` 또는 `DO_NOT_TRACK` 환경 변수를 설정하거나 `~/.config/vllm/do_not_track` 파일을 만드세요.

```bash
# Any of the following methods can disable usage stats collection
export VLLM_NO_USAGE_STATS=1
export DO_NOT_TRACK=1
mkdir -p ~/.config/vllm && touch ~/.config/vllm/do_not_track
```
