---
title: "[BaekJoon] #11557 - Yangjojang of The Year [Java][C++][Python]"
date: 2026-12-05
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-11557
media_subpath: /assets/img/posts/baekjoon-11557/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/11557)
{: .prompt-info }

---

## 1. 아이디어

술 소비량이 가장 많은 학교의 이름을 출력하는 문제다. 소비량이 같은 학교가 없다고 보장되므로 동점 처리 없이 지금까지의 최댓값과 그 이름만 들고 가면 된다. 더 클 때만 갱신한다면, 소비량이 0일 수 있으니 최댓값은 0보다 작은 값에서 시작해야 한다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;
import java.util.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringBuilder sb = new StringBuilder();

        int t = Integer.parseInt(br.readLine());
        while (t-- > 0) {
            int n = Integer.parseInt(br.readLine());

            String ans = "";
            int max = -1;
            while (n-- > 0) {
                StringTokenizer st = new StringTokenizer(br.readLine());
                String name = st.nextToken();
                int amount = Integer.parseInt(st.nextToken());
                if (amount > max) {
                    max = amount;
                    ans = name;
                }
            }

            sb.append(ans).append("\n");
        }

        System.out.println(sb);
    }
}
```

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

        vector<pair<int, string>> v(n);
        for (auto& [amount, name] : v) cin >> name >> amount;
        cout << max_element(v.begin(), v.end())->second << '\n';
    }
}
```

`std::pair`는 첫 번째 값부터 비교하므로 `(amount, name)` 순서로 담고 `std::max_element`를 썼다. 입력은 이름이 먼저라 읽는 순서는 반대다.

```python
import sys

input = sys.stdin.readline

t = int(input())
for _ in range(t):
    n = int(input())

    arr = []
    for _ in range(n):
        name, amount = input().split()
        arr.append((int(amount), name))
    print(max(arr)[1])
```

튜플은 첫 번째 값부터 비교하므로 소비량을 앞에 담아 `max`를 썼다.

---
