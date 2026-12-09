---
title: "[BaekJoon] #9663 - N-Queen [Java][C++][Python]"
date: 2026-12-08
categories: [PS, BaekJoon]
tags: ["backtracking"]
slug: baekjoon-9663
media_subpath: /assets/img/posts/baekjoon-9663/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/9663)
{: .prompt-info }

---

## 1. 아이디어

$N \times N$ 체스판에 퀸 $N$개를 서로 공격하지 못하게 놓는 방법의 수를 구하는 문제다. 대각선 방향의 공격을 빼고 생각하면 룩 $N$개를 놓는 것과 같아 행마다 하나씩, 열이 겹치지 않게 놓아야 하므로, 행 번호를 인덱스로, 그 행에서 고른 열 번호를 값으로 보면 배치 하나가 순열 하나가 된다. 따라서 순열을 만드는 백트래킹에 대각선 검사만 더하면 된다.

같은 대각선에 있는 칸들은 한 방향에서는 행과 열의 합이 같고 다른 방향에서는 행과 열의 차가 같다. 따라서 이미 쓴 열을 표시하듯 합과 차의 사용 여부도 배열에 표시해 두면, 대각선이 겹치는 칸도 바로 건너뛸 수 있다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

행과 열의 차는 음수가 될 수 있어 `n`을 더한 값을 인덱스로 썼다.

```java
import java.io.*;

public class Main {

    static int n;
    static boolean[] vis;
    static boolean[] diag1;
    static boolean[] diag2;

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        n = Integer.parseInt(br.readLine());
        vis = new boolean[n];
        diag1 = new boolean[n * 2];
        diag2 = new boolean[n * 2];

        System.out.println(dfs(0));
    }

    static int dfs(int depth) {
        if (depth == n) return 1;
        int cnt = 0;

        for (int i = 0; i < n; i++) {
            if (vis[i] || diag1[depth + i] || diag2[depth - i + n]) continue;

            vis[i] = diag1[depth + i] = diag2[depth - i + n] = true;
            cnt += dfs(depth + 1);
            vis[i] = diag1[depth + i] = diag2[depth - i + n] = false;
        }

        return cnt;
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int n;
bool vis[14];
bool diag1[28];
bool diag2[28];

int dfs(int depth) {
    if (depth == n) return 1;
    int cnt = 0;

    for (int i = 0; i < n; i++) {
        if (vis[i] || diag1[depth + i] || diag2[depth - i + n]) continue;

        vis[i] = diag1[depth + i] = diag2[depth - i + n] = true;
        cnt += dfs(depth + 1);
        vis[i] = diag1[depth + i] = diag2[depth - i + n] = false;
    }

    return cnt;
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    cin >> n;
    cout << dfs(0);
}
```

```python
import sys

input = sys.stdin.readline


def dfs(depth):
    if depth == n:
        return 1
    cnt = 0

    for i in range(n):
        if vis[i] or diag1[depth + i] or diag2[depth - i + n]:
            continue

        vis[i] = diag1[depth + i] = diag2[depth - i + n] = True
        cnt += dfs(depth + 1)
        vis[i] = diag1[depth + i] = diag2[depth - i + n] = False

    return cnt


n = int(input())
vis = [False] * n
diag1 = [False] * (n * 2)
diag2 = [False] * (n * 2)

print(dfs(0))
```

---
