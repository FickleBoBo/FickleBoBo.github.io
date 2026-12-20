---
title: "[BaekJoon] #2373 - Fibonacci Game [C++]"
date: 2026-12-18
categories: [PS, BaekJoon]
tags: ["math", "game theory"]
slug: baekjoon-2373
media_subpath: /assets/img/posts/baekjoon-2373/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/2373)
{: .prompt-info }

---

## 1. 아이디어

구슬 $N$개를 번갈아 가져가되 첫 수에는 전부를 가져갈 수 없고 이후에는 상대가 직전에 가져간 개수의 2배까지만 가져갈 수 있으며 마지막 구슬을 가져간 사람이 이기는 게임에서, 선공이 이기려면 처음에 최소 몇 개를 가져가야 하는지 구하고, 이길 수 없으면 `-1`을 출력하는 문제다.

작은 $N$부터 답을 늘어놓으면 `-1`은 $N$이 2, 3, 5, 8, 13처럼 피보나치 수일 때 나온다. 피보나치 수 $F$부터 다음 피보나치 수 직전까지의 답을 $F$의 구간이라 하면, 새 구간은 바로 앞 구간 뒤에 그 앞 구간을 이어 붙인 모양이고 뒤에 붙인 구간의 첫 `-1`만 그 구간이 시작하는 피보나치 수로 바뀐다. 예를 들어 13의 구간은 8의 구간 `-1, 1, 2, 3, 1` 뒤에 5의 구간 `-1, 1, 2`를 붙이되 그 `-1`만 5로 바꾼 것이다. 따라서 2의 구간 `-1`과 3의 구간 `-1, 1`에서 시작해 $N$의 답이 나올 때까지 구간을 이어 붙이면 된다.

![N = 2부터 20까지의 답을 2, 3, 5, 8, 13에서 시작하는 구간으로 나눈 표. 13에서 시작하는 구간 -1, 1, 2, 3, 1, 5, 1, 2는 8에서 시작하는 구간 뒤에 5에서 시작하는 구간을 이어 붙이고 뒤에 붙인 구간의 첫 -1을 5로 바꾼 것이다](segments-light.svg){: .light }
![N = 2부터 20까지의 답을 2, 3, 5, 8, 13에서 시작하는 구간으로 나눈 표. 13에서 시작하는 구간 -1, 1, 2, 3, 1, 5, 1, 2는 8에서 시작하는 구간 뒤에 5에서 시작하는 구간을 이어 붙이고 뒤에 붙인 구간의 첫 -1을 5로 바꾼 것이다](segments-dark.svg){: .dark }

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n;
    cin >> n;

    vector<int> fibo = {1, 1};
    while (fibo.back() < n) {
        fibo.push_back(fibo[fibo.size() - 1] + fibo[fibo.size() - 2]);
    }

    vector<vector<int>> rows = {{-1}, {-1, 1}};
    int cnt = rows[0].size() + rows[1].size();

    for (int i = 2; cnt < n; i++) {
        vector<int> row;

        row.insert(row.end(), rows[i - 1].begin(), rows[i - 1].end());
        row.push_back(fibo[i]);
        row.insert(row.end(), rows[i - 2].begin() + 1, rows[i - 2].end());

        cnt += row.size();
        rows.push_back(move(row));
    }

    vector<int> ans;
    for (auto& row : rows) ans.insert(ans.end(), row.begin(), row.end());
    cout << ans[n - 2];
}
```

`rows`의 처음 두 구간은 `n`이 2일 때와 3, 4일 때의 답이라 전부 이어 붙인 `ans`에서는 인덱스 `n - 2`의 원소가 답이다. `rows[i - 2]`의 첫 원소 `-1`이 놓일 자리의 답은 `fibo[i]`이므로, `fibo[i]`를 넣은 뒤 `begin() + 1`부터 이어 붙였다.

---
