---
title: "[BaekJoon] #14959 - Slot Machines [C++]"
date: 2026-12-16
categories: [PS, BaekJoon]
tags: ["string", "kmp"]
slug: baekjoon-14959
media_subpath: /assets/img/posts/baekjoon-14959/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/14959)
{: .prompt-info }

---

## 1. 아이디어

관측한 수열 $T$에서 앞의 $k$개를 빼면 나머지가 주기 $p$로 반복되도록 하는 $k$와 $p$ 중 $k + p$가 가장 작은(같으면 $p$가 가장 작은) 쌍을 구하는 문제다. $k$를 정하면 $T[k + 1]$부터 $T[n]$까지가 주기 $p$를 가지면 되므로 가능한 가장 작은 $p$는 그 구간의 최소 주기이고(같은 $k$에서 더 큰 $p$는 $k + p$도 더 크다), $k$를 0부터 $n - 1$까지 바꿔 가며 $k + p$가 가장 작은 쌍을 고른다. $k + p$가 같으면 $k$가 클수록 $p$가 작으므로 그중 $k$가 가장 큰 쌍이 답이다.

구간마다 최소 주기를 새로 구하면 $n$이 최대 1,000,000이라 시간 안에 끝나지 않지만, 주기는 순서를 거꾸로 읽어도 같은 조건이라 수열을 뒤집으면 이 구간들이 모두 하나의 수열의 접두사가 되어 KMP의 실패 함수 한 번으로 전부 얻는다. 길이 $L$인 접두사에서 길이 $p$가 주기인 것은 접두사이자 접미사인 길이 $L - p$ 문자열이 있다는 것과 같으므로, 그 접두사의 실패 함수 값(접두사이자 접미사인 가장 긴 진부분 문자열의 길이)을 $\pi(L)$이라 하면 최소 주기는 $L - \pi(L)$이고, 이 접두사는 원래 수열의 뒤쪽 $L$개이므로 $k = n - L$이다.

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

const int INF = 1'000'000;

vector<int> failure(vector<int>& s) {
    vector<int> pi(s.size());
    int j = 0;
    for (int i = 1; i < s.size(); i++) {
        while (j > 0 && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) pi[i] = ++j;
    }
    return pi;
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n;
    cin >> n;

    vector<int> v(n);
    for (int& x : v) cin >> x;
    reverse(v.begin(), v.end());

    vector<int> pi = failure(v);

    int k = 0;
    int p = INF;
    int mn = INF;
    pair<int, int> ans = {k, p};
    for (int i = n - 1; i >= 0; i--) {
        k = n - 1 - i;
        p = i + 1 - pi[i];
        if (k + p <= mn) {
            mn = k + p;
            ans = {k, p};
        }
    }

    cout << ans.first << ' ' << ans.second;
}
```

`i`는 0부터 센 인덱스라 길이 $L$인 접두사는 `i = L - 1`이고 `pi[i]`가 $\pi(L)$이다. `k`를 키워 가며 `<=`로 갱신해 `k + p`가 같으면 `k`가 큰 후보를 택했다.

---
