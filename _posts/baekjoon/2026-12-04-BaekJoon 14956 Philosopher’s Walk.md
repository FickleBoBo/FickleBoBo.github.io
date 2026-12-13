---
title: "[BaekJoon] #14956 - Philosopher’s Walk [Java][C++][Python]"
date: 2026-12-04
categories: [PS, BaekJoon]
tags: ["divide and conquer"]
slug: baekjoon-14956
media_subpath: /assets/img/posts/baekjoon-14956/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/14956)
{: .prompt-info }

---

## 1. 아이디어

한 변이 $n$인 힐베르트 곡선을 따라 $m$번째로 밟는 칸의 좌표를 구하는 문제다. 곡선은 한 변이 절반인 곡선 네 개를 왼쪽 아래, 왼쪽 위, 오른쪽 위, 오른쪽 아래 순서로 지나고 네 개의 칸 수가 같다. $m$은 1부터 세므로 $m - 1$을 한 사분면의 칸 수로 나눈 몫이 목표가 속한 사분면이고 나머지에 1을 더한 값이 그 안에서의 순번이다. 순번에 해당하는 좌표를 절반 크기에서 재귀로 구한 뒤 사분면에 맞게 옮기면 된다.

절반 크기의 곡선은 왼쪽 아래에서 들어가 오른쪽 아래로 나오며, 옮기는 방법은 사분면마다 곡선이 들어오고 나가는 방향으로 정해진다. 위쪽 두 사분면은 모양이 그대로라 평행이동만 한다. 왼쪽 아래는 위쪽으로 빠져나가야 하므로 $x$와 $y$를 맞바꾸고, 오른쪽 아래는 위에서 들어와 오른쪽 아래 끝으로 나가야 하므로 왼쪽 위와 오른쪽 아래를 잇는 대각선에 대해 뒤집어 옮긴다. 지문처럼 아래 두 사분면을 90도 돌려도 놓이는 모양은 같지만 지나는 순서가 거꾸로 되므로 회전이 아니라 대칭으로 옮긴다.

<div class="stepper" data-src="/assets/img/posts/baekjoon-14956/quadrants-{i}-{mode}.svg" data-last="11" data-alt="2×2 기본 곡선을 왼쪽 아래(x와 y 맞바꿈), 왼쪽 위(위로 평행이동), 오른쪽 위(오른쪽 위로 평행이동), 오른쪽 아래(대각선 뒤집기) 사분면에 차례로 옮겨 4×4 곡선을 만들고 m = 10이 (3, 4)임을 찾은 뒤, 완성된 4×4 곡선을 기본 곡선으로 삼아 같은 방식으로 8×8 곡선을 만들고 m = 19가 (2, 6)임을 찾는 과정"><noscript>도식은 JavaScript가 켜져 있어야 보인다.</noscript></div>

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;
import java.util.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer st = new StringTokenizer(br.readLine());

        int n = Integer.parseInt(st.nextToken());
        int m = Integer.parseInt(st.nextToken());

        int[] pos = dfs(n, m);
        System.out.println(pos[0] + " " + pos[1]);
    }

    static int[] dfs(int n, int m) {
        if (n == 1) return new int[]{1, 1};

        int len = n / 2;
        int area = len * len;

        int q = (m - 1) / area;
        int nxt = (m - 1) % area + 1;

        int[] p = dfs(len, nxt);
        int x = p[0], y = p[1];

        if (q == 0) return new int[]{y, x};
        if (q == 1) return new int[]{x, y + len};
        if (q == 2) return new int[]{x + len, y + len};
        return new int[]{2 * len - y + 1, len - x + 1};
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

pair<int, int> dfs(int n, int m) {
    if (n == 1) return {1, 1};

    int len = n / 2;
    int area = len * len;

    int q = (m - 1) / area;
    int nxt = (m - 1) % area + 1;

    auto [x, y] = dfs(len, nxt);

    if (q == 0) return {y, x};
    if (q == 1) return {x, y + len};
    if (q == 2) return {x + len, y + len};
    return {2 * len - y + 1, len - x + 1};
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n, m;
    cin >> n >> m;

    auto [x, y] = dfs(n, m);
    cout << x << ' ' << y;
}
```

```python
import sys

input = sys.stdin.readline


def dfs(n, m):
    if n == 1:
        return 1, 1

    length = n // 2
    area = length * length

    q = (m - 1) // area
    nxt = (m - 1) % area + 1

    x, y = dfs(length, nxt)

    if q == 0:
        return y, x
    if q == 1:
        return x, y + length
    if q == 2:
        return x + length, y + length
    return 2 * length - y + 1, length - x + 1


n, m = map(int, input().split())
print(*dfs(n, m))
```

---
