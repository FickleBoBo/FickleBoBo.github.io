---
title: "[BaekJoon] #2433 - The Sound of Silence [C++]"
date: 2026-12-04
categories: [PS, BaekJoon]
tags: ["data structure", "monotonic queue", "priority queue", "sliding window"]
slug: baekjoon-2433
media_subpath: /assets/img/posts/baekjoon-2433/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/2433)
{: .prompt-info }

---

## 1. 아이디어

길이 $m$인 구간마다 최댓값과 최솟값의 차이가 $c$ 이하인지 확인해 그런 구간의 시작 위치를 모두 출력하는 문제다. 구간마다 $m$개를 다시 훑으면 $n$이 $10^6$, $m$이 $10^4$일 때 연산이 약 $10^{10}$번이 되므로, 구간이 한 칸씩 밀릴 때 최댓값과 최솟값을 이어서 관리해야 한다.

최솟값을 관리하는 단조 큐는 덱으로 구현하며, 후보의 인덱스를 값이 증가하는 순서로 담는다. 새 원소보다 크거나 같은 뒤쪽 후보는 새 원소보다 먼저 구간을 벗어나면서 값도 작지 않으니 다시 최솟값이 될 일이 없어 버릴 수 있다. 인덱스는 들어온 순서대로 놓이므로 구간을 벗어날 수 있는 것은 맨 앞뿐이고, 벗어났을 때 앞에서 빼면 맨 앞이 항상 현재 구간의 최솟값이다. 최댓값은 대소 비교를 뒤집은 큐로 관리하며, 각 인덱스는 큐마다 한 번 들어가고 많아야 한 번 나오므로 전체가 $O(n)$이다.

우선순위 큐로도 풀 수 있는데, 최솟값용과 최댓값용 큐에 값과 인덱스를 함께 넣는다. 구간을 벗어난 원소를 곧바로 찾아 지우기는 어렵지만, 필요한 것은 맨 위의 값뿐이므로 맨 위가 구간 밖인 동안만 꺼내면 된다. 구간을 벗어난 원소가 안쪽에 남아 큐의 크기가 $n$까지 커질 수 있으므로 $O(n \log n)$이다.

---

## 2. 코드

### 풀이 1: 단조 큐 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n, m, c;
    cin >> n >> m >> c;

    vector<int> v(n);
    for (int& x : v) cin >> x;

    deque<int> minDq, maxDq;
    bool hasSilence = false;

    for (int i = 0; i < n; i++) {
        if (!minDq.empty() && minDq.front() == (i - m)) {
            minDq.pop_front();
        }

        while (!minDq.empty() && v[i] <= v[minDq.back()]) {
            minDq.pop_back();
        }
        minDq.push_back(i);

        if (!maxDq.empty() && maxDq.front() == (i - m)) {
            maxDq.pop_front();
        }

        while (!maxDq.empty() && v[i] >= v[maxDq.back()]) {
            maxDq.pop_back();
        }
        maxDq.push_back(i);

        if ((i >= m - 1) && (v[maxDq.front()] - v[minDq.front()] <= c)) {
            cout << i - m + 2 << '\n';
            hasSilence = true;
        }
    }

    if (!hasSilence) cout << "NONE";
}
```

---

### 풀이 2: 우선순위 큐 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n, m, c;
    cin >> n >> m >> c;

    vector<int> v(n);
    for (int& x : v) cin >> x;

    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> minPq;
    priority_queue<pair<int, int>> maxPq;
    bool hasSilence = false;

    for (int i = 0; i < n; i++) {
        while (!minPq.empty() && minPq.top().second <= (i - m)) {
            minPq.pop();
        }
        minPq.push({v[i], i});

        while (!maxPq.empty() && maxPq.top().second <= (i - m)) {
            maxPq.pop();
        }
        maxPq.push({v[i], i});

        if ((i >= m - 1) && (maxPq.top().first - minPq.top().first <= c)) {
            cout << i - m + 2 << '\n';
            hasSilence = true;
        }
    }

    if (!hasSilence) cout << "NONE";
}
```

---
