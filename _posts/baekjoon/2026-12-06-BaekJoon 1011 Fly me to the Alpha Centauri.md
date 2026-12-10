---
title: "[BaekJoon] #1011 - Fly me to the Alpha Centauri [Java][C++][Python]"
date: 2026-12-06
categories: [PS, BaekJoon]
tags: ["math"]
slug: baekjoon-1011
media_subpath: /assets/img/posts/baekjoon-1011/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/1011)
{: .prompt-info }

---

## 1. 아이디어

직전 이동과 1광년까지만 차이 나게 이동할 수 있고 첫 이동과 마지막 이동은 1광년이어야 할 때, $x$에서 $y$까지 가는 최소 이동 횟수를 구하는 문제다. $k$번 이동해서 가장 멀리 가려면 1부터 하나씩 올렸다가 다시 1까지 내리면 된다.

| 이동 횟수 | 이동 거리     | 최대 거리 |
| --------- | ------------- | --------- |
| 1         | `1`           | 1         |
| 2         | `1 1`         | 2         |
| 3         | `1 2 1`       | 4         |
| 4         | `1 2 2 1`     | 6         |
| 5         | `1 2 3 2 1`   | 9         |
| 6         | `1 2 3 3 2 1` | 12        |

최대 거리보다 짧게 가야 하면 가장 긴 이동을 1씩 줄이면 되므로, $k$번 이동으로 $k$광년부터 그 최대 거리까지 모두 맞출 수 있다. 예를 들어 거리 5는 `1 2 2 1`에서 가장 긴 이동 하나를 1 줄인 `1 2 1 1`로 갈 수 있다. 따라서 답은 최대 거리가 $d = y - x$ 이상이 되는 가장 작은 이동 횟수다.

표에서 양의 정수 $n$에 대해 최대 거리는 $2n - 1$번일 때 $n^2$, $2n$번일 때 $n(n + 1)$이다. 그러므로 $n = \lfloor \sqrt{d} \rfloor$라 하면 $d = n^2$일 때 $2n - 1$번, $n^2 < d \le n(n + 1)$일 때 $2n$번, 그보다 멀면 $2n + 1$번이다.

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
            StringTokenizer st = new StringTokenizer(br.readLine());
            int x = Integer.parseInt(st.nextToken());
            int y = Integer.parseInt(st.nextToken());

            int n = (int) Math.sqrt(y - x);
            if (y - x == n * n) {
                sb.append(2 * n - 1).append("\n");
            } else if (y - x > n * (n + 1)) {
                sb.append(2 * n + 1).append("\n");
            } else {
                sb.append(2 * n).append("\n");
            }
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
        int x, y;
        cin >> x >> y;

        int n = sqrt(y - x);
        if (y - x == n * n) {
            cout << 2 * n - 1 << '\n';
        } else if (y - x > n * (n + 1)) {
            cout << 2 * n + 1 << '\n';
        } else {
            cout << 2 * n << '\n';
        }
    }
}
```

```python
import math
import sys

input = sys.stdin.readline

t = int(input())
for _ in range(t):
    x, y = map(int, input().split())

    n = math.isqrt(y - x)
    if y - x == n * n:
        print(2 * n - 1)
    elif y - x > n * (n + 1):
        print(2 * n + 1)
    else:
        print(2 * n)
```

`math.isqrt`로 부동소수점 오차 없이 정수 제곱근을 구했다. `math.isqrt`는 Python 3.8부터 쓸 수 있다.

---
