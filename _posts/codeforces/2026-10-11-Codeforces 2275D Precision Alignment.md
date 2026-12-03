---
title: "[Codeforces] #2275D - Precision Alignment [C++]"
date: 2026-10-11
categories: [PS, Codeforces]
tags: ["binary search", "parametric search"]
slug: codeforces-2275d
media_subpath: /assets/img/posts/codeforces-2275d/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://codeforces.com/problemset/problem/2275/D)
{: .prompt-info }

---

## 1. 아이디어

실험실마다 합 $a_i + b_i + c_i$가 있고, 연산을 최대 $k$번 해서 합의 최솟값 $S$를 최대로 만드는 문제다.

연산 하나는 값 하나를 많아야 1 바꾸므로 합이 1을 넘게 늘지 않고, 한 실험실 안의 값만 보고 바꾸므로 실험실끼리 서로 영향을 주지 않는다. 그래서 $S$를 정하면 합이 $S$ 미만인 실험실마다 합을 $S$까지 올리는 최소 연산 횟수를 구해 더하고, 그 총 횟수가 $k$ 이하인지로 가능 여부가 갈린다. $S$가 커져도 필요한 횟수는 줄지 않아 이 판정이 단조이므로, 이분 탐색으로 최대 $S$를 구한다. 남은 일은 실험실 하나의 합을 부족분 $d$만큼 올리는 최소 비용을 구하는 것이다.

$a_i > b_i$이면 $c_i$를, $b_i > c_i$이면 $a_i$를 바꿀 때마다 그 값이 1씩 올라 연산을 해도 이 조건이 그대로 유지되므로, 합을 $d$ 올리는 데 $d$번이 든다.

이 두 경우가 아니면 $a_i \le b_i \le c_i$이고, 세 연산이 더하는 값이 모두 0 이하라 어떤 연산도 합을 늘리지 못한다. 세 값이 모두 같으면 값이 아예 바뀌지 않아 합을 올릴 수 없다.

그렇지 않으면 합을 올리기 위해 합을 깎아서라도 $a_i > b_i$나 $b_i > c_i$인 상태로 먼저 빠져나와야 한다. 앞의 것은 $b_i$를 $b_i - a_i + 1$번, 뒤의 것은 $c_i$를 $c_i - b_i + 1$번 내려야 만들어진다. $b_i$를 내리면 $c_i - b_i$가 커지고 $c_i$를 내려도 $b_i - a_i$는 그대로이며 $a_i$를 내려도 어느 쪽에도 도움이 안 되므로 적은 쪽인 $m = \min(b_i - a_i, c_i - b_i) + 1$번이 최소이다($a_i = b_i$이면 $c_i$는 내려가지 않지만 이때 $m = 1$이라 $b_i$ 쪽이 최소이다).

내릴 때마다 합이 정확히 1씩 깎이고 빠져나온 뒤에도 연산 한 번에 합은 많아야 1 오르므로, 깎인 합을 되찾는 데 다시 $m$번이 들어 $2m$번 뒤에야 원래 합이 되고 그다음부터 연산마다 1씩 오른다. 따라서 이런 실험실에서 합을 $d$ 올리는 비용은 $d$에 $2m$을 더한 값이다.

예를 들어 $(1, 2, 3)$은 $m = 2$라 아래처럼 $b$를 두 번 내려 $a > b$를 만든 뒤 $c$를 올리며, 네 번 만에야 원래 합 6으로 돌아오므로 합을 1 올리는 데 5번이 든다.

![(a, b, c) = (1, 2, 3)에서 b를 2에서 0까지 두 번 내려 a > b를 만든 뒤 c를 3에서 6까지 세 번 올려, 합이 6, 5, 4, 5, 6, 7로 바뀌며 합을 1 올리는 데 5번이 드는 과정](stuck-lab-light.gif){: .light }
![(a, b, c) = (1, 2, 3)에서 b를 2에서 0까지 두 번 내려 a > b를 만든 뒤 c를 3에서 6까지 세 번 올려, 합이 6, 5, 4, 5, 6, 7로 바뀌며 합을 1 올리는 데 5번이 드는 과정](stuck-lab-dark.gif){: .dark }

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

const long long INF = 1'000'000'000'000'000'000;

long long upperBound(int n, long long k, vector<long long>& sum, vector<long long>& cost) {
    long long lo = *min_element(sum.begin(), sum.end());
    long long hi = lo + k + 1;
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        long long need = 0;
        for (int i = 0; i < n && need <= k; i++) {
            if (sum[i] < mid) need += cost[i] + (mid - sum[i]);
        }

        if (need <= k) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }

    return lo;
}

void solve() {
    int n;
    long long k;
    cin >> n >> k;

    vector<long long> sum(n), cost(n);
    for (int i = 0; i < n; i++) {
        long long a, b, c;
        cin >> a >> b >> c;

        sum[i] = a + b + c;
        if (a == b && b == c) {
            cost[i] = INF;
        } else if (a <= b && b <= c) {
            cost[i] = 2 * (min(b - a, c - b) + 1);
        }
    }

    cout << upperBound(n, k, sum, cost) - 1 << '\n';
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int t;
    cin >> t;
    while (t--) solve();
}
```

`cost`에는 $d$ 외에 더 드는 횟수만 담아 `a > b`이거나 `b > c`인 실험실은 초기값 0 그대로이고, 값이 모두 같은 실험실은 $10^{18}$으로 두되 `need`가 `k`를 넘는 즉시 반복을 멈춰 `long long`이 넘치지 않게 했다. 탐색은 가능한 마지막 $S$의 다음 값에서 끝나므로 출력에서 1을 뺐다.

---
