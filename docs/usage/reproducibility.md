# 재현성 {#reproducibility}

<!-- upstream-blob: ef34855ef4ff479d56259655bb9ba67e48a5dd3c -->

vLLM은 성능을 우선하기 때문에 기본 설정에서는 같은 입력으로 여러 번 실행해도 결과가 달라질 수 있습니다.
같은 결과를 재현하려면 실행 모드에 따라 다음과 같이 설정하세요.

- **오프라인 모드**에서는 두 가지 방법 중 하나를 선택할 수 있습니다.
  `VLLM_ENABLE_V1_MULTIPROCESSING=0`으로 설정하면 같은 조건에서 실행할 때마다 스케줄링 결과가 같아집니다. 이를 결정적 스케줄링(deterministic scheduling)이라고 합니다.
  또는 [배치 불변성(batch invariance)](../features/batch_invariance.md)을 활성화하면 스케줄링이 달라져도 같은 출력을 얻을 수 있습니다.
- **온라인 모드**에서는 [배치 불변성](../features/batch_invariance.md)을 활성화하는 방법만 사용할 수 있습니다.

오프라인 모드에서 결과를 재현하는 예제는 [examples/rl/batch_invariance/reproducibility_offline.py](../../examples/rl/batch_invariance/reproducibility_offline.py)를 참고하세요.

!!! warning "경고"

    `VLLM_ENABLE_V1_MULTIPROCESSING=0`으로 설정하면 [LLM][vllm.LLM] 인스턴스를 만드는 사용자 코드의 난수 생성기 상태도 바뀝니다.
    이후 사용자 코드에서 생성하는 난수도 이 설정의 영향을 받을 수 있습니다.

!!! note "참고"

    위와 같이 설정하더라도 같은 하드웨어에서 같은 버전의 vLLM을 실행할 때만 결과를 재현할 수 있습니다.

## 전역 시드 설정하기 {#setting-the-global-seed}

시드(seed)는 난수를 생성할 때 사용하는 초깃값입니다.
vLLM에서는 `seed` 매개변수로 여러 난수 생성기의 상태를 제어합니다.

시드 값을 지정하면 vLLM은 그 값으로 Python의 `random`과 NumPy의 `np.random`을 초기화합니다.
PyTorch의 난수 생성기도 `torch.manual_seed`를 호출해 같은 값으로 초기화합니다.

### 기본 동작 {#default-behavior}

V1에서는 `seed`를 따로 지정하지 않으면 기본값인 `0`으로 각 워커의 난수 생성기를 초기화합니다.
실행할 때마다 같은 시드로 초기화하므로 샘플링 온도(temperature)가 0보다 큰 경우(`temperature > 0`)에도 일관된 결과를 얻을 수 있습니다.

V1에서는 시드 설정을 해제할 수 없습니다. 추측 디코딩(speculative decoding)과 같은 작업에서는 여러 워커가 각각 샘플링을 수행해도 같은 출력을 선택해야 하기 때문입니다.
자세한 내용은 <https://github.com/vllm-project/vllm/pull/17929>를 참고하세요.

!!! note "참고"

    vLLM이 사용자 코드의 난수 생성기 상태를 바꾸는 경우는 워커가 [LLM][vllm.LLM] 인스턴스를 만드는 코드와 같은 프로세스에서 실행될 때뿐입니다.
    `VLLM_ENABLE_V1_MULTIPROCESSING=0`으로 설정하면 이렇게 동작합니다.

    기본 설정인 `VLLM_ENABLE_V1_MULTIPROCESSING=1`에서는 워커가 별도 프로세스에서 실행됩니다.
    따라서 vLLM이 설정한 시드 때문에 이후 사용자 코드에서 난수를 사용하는 연산이 매번 같은 결과를 내는 일은 없습니다.
