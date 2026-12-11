---
title: "[BaekJoon] #16187 - Game on Plane [C++]"
date: 2026-12-05
categories: [PS, BaekJoon]
tags: ["dynamic programming", "math", "game theory", "sprague grundy"]
slug: baekjoon-16187
media_subpath: /assets/img/posts/baekjoon-16187/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/16187)
{: .prompt-info }

---

## 1. 아이디어

정$N$각형의 꼭짓점 두 개를 잇는 선분을 기존 선분과 내부에서 만나지 않게 번갈아 긋다가 먼저 볼록 다각형을 완성하는 쪽이 이기는 게임에서, 이기려면 선공과 후공 중 어느 쪽을 골라야 하는지 구하는 문제다.

핵심은 이미 다른 선분의 끝점인 점을 다시 쓰면 바로 진다는 것이다. 그런 수가 처음 나왔을 때, 선분 $ab$의 끝점 $b$에서 새 선분 $bc$를 그었다고 하자. 그전까지의 선분은 끝점을 공유하지 않았으므로 이 수로는 다각형이 완성되지 않지만, 상대는 곧장 선분 $ac$를 그어 삼각형을 완성할 수 있다. $ac$를 가로지르는 선분이 있으려면 $ab$나 $bc$까지 가로지르거나 $b$를 끝점으로 가져야 하는데, 그런 선분은 있을 수 없기 때문이다. 따라서 두 사람은 아직 쓰지 않은 점끼리만 잇게 되고, 그렇게 둘 수 없는 사람이 진다.

선분 하나를 그으면 두 점이 없어지면서 남은 점이 선분의 양쪽으로 갈리는데, 서로 다른 쪽의 점은 이을 수 없으므로 두 쪽은 독립된 게임이다. 점이 $i$개일 때 한 수를 두면 양쪽에 $j$개와 $i - 2 - j$개가 남으므로($0 \le j \le i - 2$), 점 $i$개의 그런디 값은 모든 $j$에 대해 두 쪽의 그런디 값을 XOR한 값들에 없는 가장 작은 음이 아닌 정수(MEX)다. 점이 0개나 1개면 그런디 값이 0이고, 점 $N$개의 그런디 값이 0이 아니면 선공이 이긴다.

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int grundy[1 + 5000];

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

    for (int i = 2; i <= 5000; i++) {
        vector<int> nxt;

        for (int j = 0; j <= (i - 2) / 2; j++) {
            nxt.push_back(grundy[j] ^ grundy[i - 2 - j]);
        }

        grundy[i] = mex(nxt);
    }

    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;
        cout << (grundy[n] ? "First\n" : "Second\n");
    }
}
```

양쪽의 점의 수를 서로 바꿔도 XOR한 값은 같으므로 `j`는 `(i - 2) / 2`까지만 훑었다. `mex`는 넘겨받은 값의 개수 `n`보다 큰 답을 낼 수 없으므로 그보다 큰 값은 표시하지 않았다.

---
