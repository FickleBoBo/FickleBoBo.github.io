---
title: "[BaekJoon] #9732 - Division Game [C++]"
date: 2026-12-10
categories: [PS, BaekJoon]
tags: ["dynamic programming", "math", "game theory", "sprague grundy"]
slug: baekjoon-9732
media_subpath: /assets/img/posts/baekjoon-9732/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/9732)
{: .prompt-info }

---

## 1. 아이디어

양의 정수로 채운 행렬을 두고 두 사람이 번갈아 하는 게임에서 선공의 승패를 구하는 문제다. 자기 차례에는 행 하나를 정해 그 행에서 1보다 큰 수를 하나 이상 골라 각각 1이 아닌 약수로 나누며, 행렬을 모두 `1`로 만든 사람이 이긴다.

수 $x$ 하나만 놓고 보면 1이 아닌 약수 $d$로 나눠 $x / d$로 바꿀 수 있으므로, $x$의 그런디 값은 이렇게 만들 수 있는 몫들의 그런디 값에 없는 가장 작은 음이 아닌 정수(MEX)이고 `1`의 그런디 값은 0이다. 수는 $10{,}000$ 이하라 작은 수부터 차례로 모든 값을 미리 구해 둘 수 있다.

이렇게 구한 값은 중복을 포함한 소인수의 개수와 같다. 어떤 약수로 나누느냐에 따라 소인수를 1개부터 전부까지 원하는 만큼 없앨 수 있고 늘릴 수는 없으므로, 그런디 값이 $g$인 수는 돌이 $g$개인 님 더미와 똑같이 움직인다.

한 차례에 같은 행의 수를 여러 개 나눌 수 있으므로 행 하나에서 할 수 있는 일은 그 행의 그런디 값 합을 원하는 만큼 줄이는 것이고, 결국 행 하나가 돌이 그 합만큼 있는 더미 하나가 된다. 따라서 행마다 그런디 값을 더한 뒤, 그 합들을 XOR한 값이 0이 아니면 선공이 이긴다.

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int mex(vector<int>& v) {
    int n = v.size();
    vector<bool> seen(1 + n);
    for (int x : v) {
        if (x <= n) seen[x] = true;
    }

    int g = 0;
    while (seen[g]) g++;
    return g;
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    vector<int> grundy(1 + 10000);
    for (int i = 2; i <= 10000; i++) {
        vector<int> nxt;

        for (int j = 2; j <= i; j++) {
            if (i % j == 0) nxt.push_back(grundy[i / j]);
        }

        grundy[i] = mex(nxt);
    }

    int t;
    cin >> t;

    for (int tc = 1; tc <= t; tc++) {
        int n, m;
        cin >> n >> m;

        int nimSum = 0;
        for (int i = 0; i < n; i++) {
            int g = 0;
            for (int j = 0; j < m; j++) {
                int x;
                cin >> x;
                g += grundy[x];
            }
            nimSum ^= g;
        }

        cout << "Case #" << tc << ": " << (nimSum ? "YES\n" : "NO\n");
    }
}
```

`mex`는 넘겨받은 값의 개수 `n`보다 큰 답을 낼 수 없으므로 그보다 큰 값은 표시하지 않았다.

---
