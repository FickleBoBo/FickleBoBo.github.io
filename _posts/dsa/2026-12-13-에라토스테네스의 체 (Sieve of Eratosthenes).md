---
title: "[DSA] 에라토스테네스의 체 (Sieve of Eratosthenes)"
description: "소수의 배수를 차례로 지워 주어진 수 이하의 소수를 한 번에 구하는 알고리즘"
date: 2026-12-13
categories: [DSA]
tags: ["math", "number theory", "sieve of eratosthenes"]
slug: dsa-sieve-of-eratosthenes
media_subpath: /assets/img/posts/dsa-sieve-of-eratosthenes/
image:
  path: preview.png
math: true
---

## 1. 에라토스테네스의 체

에라토스테네스의 체(Sieve of Eratosthenes)는 $N$ 이하의 소수를 한 번에 모두 구하는 알고리즘이다. 2부터 차례로 보며 아직 지워지지 않은 수를 소수로 확정하고 그 소수의 배수를 지우는 일을 반복하면, 끝까지 지워지지 않은 수가 소수가 된다. 소수 $p$의 배수는 $p^2$부터 지우면 충분하고 $p^2 > N$이 되면 더 지울 것이 없어 멈춘다. 시간 복잡도는 $O(N \log \log N)$, 공간 복잡도는 $O(N)$이다.

소수는 1과 자기 자신 외에는 약수가 없는 2 이상의 자연수이고, 소수가 아닌 2 이상의 수는 합성수다. 체는 "이 수가 소수인가"를 수마다 따로 묻는 대신 "$N$ 이하에서 어떤 수가 소수인가"를 한꺼번에 답한다. 합성수를 소수의 배수로 직접 지워 걸러 내는 모습이 체(sieve)와 같다.

---

## 2. 성능

### 2.1 시간 복잡도

소수 $p$의 차례에서는 배수를 $N / p$번 이하로 지우고, 소수의 배수만 지우므로 총 횟수는 다음 값 이하다.

$$
\sum_{p \le N} \frac{N}{p} = N \sum_{p \le N} \frac{1}{p}
$$

소수의 역수의 합은 $\ln \ln N$에 상수를 더한 값으로 근사된다는 결과가 있고([Mertens' theorems](https://en.wikipedia.org/wiki/Mertens%27_theorems)), 이에 따라 총 횟수는 $N \ln \ln N + O(N)$ 이하라 시간 복잡도는 $O(N \log \log N)$이다.

예를 들어 $N = 10^7$일 때 지운 횟수는 같은 수를 여러 번 지운 것까지 세어 약 2,285만 번으로, $N$의 2.3배 정도다.

### 2.2 공간 복잡도

길이 $N + 1$의 배열 하나를 쓰므로 공간 복잡도는 $O(N)$이다. 원소 하나를 1바이트로 두면 $N = 10^7$에서 약 10MB다.

### 2.3 활용과 한계

에라토스테네스의 체는 $N$ 이하의 소수를 모두 출력하거나 세는 문제, 같은 범위 안에서 소수 여부를 여러 번 묻는 문제, 소수 목록이 투 포인터나 BFS 같은 다른 알고리즘의 재료가 되는 문제에서 쓴다. 쿼리마다 판정하지 않고 표를 한 번 만들어 재사용하는 것이 핵심이다.

반대로 수 하나를 2부터 제곱근까지 나눠 보는 시행 나눗셈은 판정 하나에 $O(\sqrt{N})$이라, 판정할 수가 $Q$개이고 모두 $N$ 이하라면 $O(Q\sqrt{N})$이고 에라토스테네스의 체는 $O(N \log \log N + Q)$다. $Q$가 작으면 표를 만드는 비용이 아깝고 시행 나눗셈이 더 단순하고 충분하다. 또 $N$이 아주 커지면 $O(N)$ 메모리가 병목이 되어, 홀수만 저장하거나 구간 체를 쓴다.

---

## 3. 진행 과정

$N = 100$에서 2, 3, 5, 7의 배수를 차례로 지우는 과정이다.

<div class="stepper" data-src="/assets/img/posts/dsa-sieve-of-eratosthenes/sieve-100-{i}-{mode}.svg" data-last="9" data-alt="1은 처음부터 소수가 아니라 제외하고, 1부터 100까지의 10×10 격자에서 2, 3, 5, 7의 배수를 차례로 지워 새로 지운 수가 49, 16, 6, 3개씩이고 누적 74개가 지워지며, 남은 25개가 100 이하의 소수로 확정되는 과정"><noscript>도식은 JavaScript가 켜져 있어야 보인다.</noscript></div>

---

## 4. 원리

### 4.1 지워지지 않은 수가 소수인 이유

2부터 $N$까지 차례로 보며, 아직 지워지지 않은 수 $p$를 만나면 $p$를 소수로 확정하고 $p$의 배수($2p, 3p, \dots$)를 지운다. 합성수 $m$은 $m$보다 작은 소수 $q$로 나누어떨어지고 $q$는 $m$보다 먼저 확정되어 배수를 지우므로, 합성수는 반드시 지워진다. 반대로 소수는 자기보다 작은 2 이상의 수로 나누어떨어지지 않아 다른 수의 배수로 지워지지 않는다. 따라서 $p$를 만났을 때 지워져 있지 않다면 $p$는 소수다.

### 4.2 $p^2$부터 지워도 되는 이유

소수 $p$의 배수 $kp$ ($2 \le k < p$)는 $k$의 소인수 $q$ ($q \le k < p$)의 배수이기도 하다. $kp \ge qp > q^2$이고 $q$는 $p$보다 먼저 확정되므로, $kp$는 $q$의 차례에 $q^2$ 이상의 배수로 이미 지워졌다. 그래서 $p$의 차례에는 $k \ge p$인 배수, 즉 $p^2$부터 지우면 충분하다.

### 4.3 $\sqrt{N}$ 이하의 소수만 확정해도 되는 이유

합성수 $m \le N$의 가장 작은 소인수를 $q$라 하면 $m = q \times r$이고 $r$의 소인수도 모두 $q$ 이상이므로 $r \ge q$다. 따라서 $q^2 \le m \le N$이라 $q \le \sqrt{N}$이고, $m$은 $q$의 차례에 $q^2$ 이상의 배수로 지워진다. 그래서 $p^2 \le N$인 소수 $p$의 차례만 돌려도 모든 합성수가 지워지고, 그때까지 남은 수는 모두 소수다.

---

## 5. 코드

배열 `isPrime[i]`가 $i$가 소수인지를 나타낸다. 모두 `true`로 두고 0과 1을 `false`로 바꾼 뒤, 소수 $i$를 만날 때마다 $i^2$부터 $i$씩 건너뛰며 지운다. 코드는 $N \ge 1$을 가정한다.

### 5.1 에라토스테네스의 체 [Java]

```java
static boolean[] sieve(int n) {
    boolean[] isPrime = new boolean[1 + n];
    Arrays.fill(isPrime, true);
    isPrime[0] = isPrime[1] = false;

    for (int i = 2; i * i <= n; i++) {
        if (isPrime[i]) {
            for (int j = i * i; j <= n; j += i) {
                isPrime[j] = false;
            }
        }
    }
    return isPrime;
}
```

### 5.2 에라토스테네스의 체 [C++]

```cpp
const int MAX_N = 1 + 10'000'000;
bool isPrime[MAX_N];

void sieve(int n) {
    fill(isPrime, isPrime + n + 1, true);
    isPrime[0] = isPrime[1] = false;

    for (int i = 2; i * i <= n; i++) {
        if (isPrime[i]) {
            for (int j = i * i; j <= n; j += i) {
                isPrime[j] = false;
            }
        }
    }
}
```

전역 배열은 크기가 고정이라 `MAX_N`이 $N + 1$ 이상이어야 한다.

### 5.3 에라토스테네스의 체 [Python]

```python
import math


def sieve(n):
    is_prime = [True] * (1 + n)
    is_prime[0] = is_prime[1] = False

    for i in range(2, math.isqrt(n) + 1):
        if is_prime[i]:
            is_prime[i * i :: i] = [False] * len(range(i * i, n + 1, i))
    return is_prime
```

제곱근은 [`math.isqrt`](https://docs.python.org/3/library/math.html#math.isqrt)(Python 3.8부터)로 정수 그대로 구해 부동소수점 오차를 피했다. 안쪽 반복은 슬라이스 대입 한 줄로 쓰며, 확장 슬라이스에 대입하려면 길이가 같아야 해서 오른쪽을 `len(range(i * i, n + 1, i))`개의 `False`로 만들었다.

---

## 6. 주의점

0과 1은 소수가 아니지만 체가 지우지 못하므로 초기화에서 직접 `false`로 둔다.

에라토스테네스의 체는 상한 $N$을 알아야 만들 수 있다. $k$번째 소수처럼 상한을 모르는 문제는 $k$의 최댓값에 대해 미리 한 번 돌려 보는 것이 일반적이다. 넉넉하게 잡은 크기(예: $10^7$)로 체를 돌려 최댓값 $k$번째 소수를 찾고, 그 값으로 크기를 다시 잡는다. $k = 500{,}000$이면 7,368,787이 나온다. $k$번째 소수는 $k \ln k$보다 크다는 부등식([Prime-counting function](https://en.wikipedia.org/wiki/Prime-counting_function#Inequalities))도 있지만, 이 값은 하한이라 크기를 잡는 데는 쓸 수 없다. 이 경우 $k \ln k$는 6,561,182로 실제 값보다 약 12% 작다.

Python의 리스트는 칸당 8바이트라서 $N = 10^7$에서 80MB(CPython에서 측정)가 든다. `bytearray`로 두면 칸당 1바이트라 10MB로 줄어든다.

---

## 7. 연습 문제

| 문제                                                                           | 풀이                           |
| ------------------------------------------------------------------------------ | ------------------------------ |
| [[BaekJoon] #1929 - 소수 구하기](https://www.acmicpc.net/problem/1929)         | [풀이](/posts/baekjoon-1929/)  |
| [[BaekJoon] #2960 - 에라토스테네스의 체](https://www.acmicpc.net/problem/2960) | [풀이](/posts/baekjoon-2960/)  |
| [[BaekJoon] #4948 - 베르트랑 공준](https://www.acmicpc.net/problem/4948)       | [풀이](/posts/baekjoon-4948/)  |
| [[BaekJoon] #17103 - 골드바흐 파티션](https://www.acmicpc.net/problem/17103)   | [풀이](/posts/baekjoon-17103/) |
| [[BaekJoon] #15965 - K번째 소수](https://www.acmicpc.net/problem/15965)        | [풀이](/posts/baekjoon-15965/) |
| [[BaekJoon] #1644 - 소수의 연속합](https://www.acmicpc.net/problem/1644)       | [풀이](/posts/baekjoon-1644/)  |
| [[BaekJoon] #1963 - 소수 경로](https://www.acmicpc.net/problem/1963)           | [풀이](/posts/baekjoon-1963/)  |

---

## 참고 자료

- [cp-algorithms - Sieve of Eratosthenes](https://cp-algorithms.com/algebra/sieve-of-eratosthenes.html)
- [Wikipedia - Sieve of Eratosthenes](https://en.wikipedia.org/wiki/Sieve_of_Eratosthenes)
- [Wolfram MathWorld - Sieve of Eratosthenes](https://mathworld.wolfram.com/SieveofEratosthenes.html)

---
