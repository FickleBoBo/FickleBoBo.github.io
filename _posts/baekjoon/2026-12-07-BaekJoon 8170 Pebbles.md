---
title: "[BaekJoon] #8170 - Pebbles [C++]"
date: 2026-12-07
categories: [PS, BaekJoon]
tags: ["math", "game theory", "sprague grundy"]
slug: baekjoon-8170
media_subpath: /assets/img/posts/baekjoon-8170/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/8170)
{: .prompt-info }

---

## 1. 아이디어

돌 더미가 왼쪽부터 크기가 줄지 않게 놓여 있다. 번갈아 한 더미를 골라 왼쪽 더미보다 작아지지 않는 만큼 돌을 가져가고, 가져갈 수 없는 사람이 지는 게임의 승자를 구하는 문제다.

가져갈 수 있는 개수가 왼쪽 더미에 묶여 있어 더미끼리 독립이 아니므로, 더미의 크기 대신 각 더미에서 최대 몇 개를 가져갈 수 있는지, 즉 왼쪽 더미와의 차이(가장 왼쪽 더미는 크기 그대로)를 본다. 한 더미에서 $t$개를 가져가면 그 자리의 값은 $t$ 줄고 오른쪽 자리의 값은 $t$ 늘어나므로, 결국 한 자리의 값 중 원하는 만큼을 바로 오른쪽 자리로 미는 게임이 되고, 맨 오른쪽 자리에서 민 값은 사라진다. 예를 들어 더미 `1 2 4`의 차이는 `1 1 2`인데, 가운데 더미에서 돌 1개를 가져가 `1 1 4`로 만들면 차이는 `1 0 3`이 되어 1이 오른쪽으로 한 칸 옮겨 간다.

맨 오른쪽 자리를 0번으로 하고 왼쪽으로 번호를 매기면 홀수 번 자리는 승패에 영향을 주지 못한다. 상대가 홀수 번 자리에서 짝수 번 자리로 값을 밀어도, 곧바로 그만큼을 한 칸 더 밀면 짝수 번 자리가 원래대로 돌아오기 때문이다. 그러면 짝수 번 자리만 보면 되는데, 여기서 값을 미는 것은 그 자리의 값을 줄이는 것일 뿐이라 짝수 번 자리들은 서로 독립인 님 게임이 된다. 따라서 짝수 번 자리의 값을 모두 XOR한 값이 0이 아니면 선공이 이긴다.

<div class="stepper" data-src="/assets/img/posts/baekjoon-8170/mirroring-{i}-{mode}.svg" data-last="4" data-alt="더미 2 2에서 선공이 한 자리의 값을 오른쪽으로 밀 때마다 후공이 곧바로 0번 자리에서 밀어내 짝수 번 자리의 XOR이 매번 다시 0이 되고, 마지막에 선공이 가져갈 돌이 없어 지는 과정"><noscript>도식은 JavaScript가 켜져 있어야 보인다.</noscript></div>

<div class="stepper" data-src="/assets/img/posts/baekjoon-8170/winning-move-{i}-{mode}.svg" data-last="1" data-alt="더미 1 2 4에서 맨 오른쪽 더미의 돌 1개를 가져가 짝수 번 자리의 XOR을 3에서 0으로 만드는 첫 수"><noscript>도식은 JavaScript가 켜져 있어야 보인다.</noscript></div>

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;

        vector<int> piles(1 + n);
        for (int i = 1; i <= n; i++) cin >> piles[i];

        int nimSum = 0;
        for (int i = n; i >= 1; i -= 2) nimSum ^= (piles[i] - piles[i - 1]);
        cout << (nimSum ? "TAK\n" : "NIE\n");
    }
}
```

---
