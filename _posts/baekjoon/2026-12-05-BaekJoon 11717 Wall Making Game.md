---
title: "[BaekJoon] #11717 - Wall Making Game [C++]"
date: 2026-12-05
categories: [PS, BaekJoon]
tags:
  [
    "dynamic programming",
    "interval dp",
    "math",
    "game theory",
    "sprague grundy",
  ]
slug: baekjoon-11717
media_subpath: /assets/img/posts/baekjoon-11717/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/11717)
{: .prompt-info }

---

## 1. 아이디어

일부 칸에 표시가 있는 보드에서 표시가 없는 빈칸을 번갈아 하나씩 골라 그 칸에서 상하좌우로 벽을 세우고, 고를 빈칸이 없는 사람이 지는 게임의 승자를 구하는 문제다.

벽은 다른 벽이나 보드 끝에 닿을 때까지 뻗고, 표시된 칸은 벽을 막지 못한다. 그래서 한 칸을 고르면 직사각형 보드가 십자 모양의 벽을 경계로 네 개의 작은 직사각형(크기가 0일 수도 있다)으로 나뉜다. 나뉜 직사각형 안에서 다시 칸을 골라도 마찬가지이므로 남는 영역은 게임 내내 직사각형이다.

네 직사각형은 서로 영향을 주지 않는 별개의 게임이므로, 스프라그-그런디 정리에 따라 나뉜 상태의 그런디 값은 네 직사각형의 그런디 값을 XOR한 것이다. 한 직사각형에서 고를 수 있는 칸마다 이 값을 구해 모았을 때, 거기에 없는 가장 작은 음이 아닌 정수(MEX)가 그 직사각형의 그런디 값이다. 보드 전체의 그런디 값이 0이 아니면 선공이 이긴다.

표시된 칸의 위치에 따라 크기가 같은 직사각형도 그런디 값이 다를 수 있으므로, 직사각형은 크기가 아니라 두 꼭짓점의 좌표로 구분해야 한다. 그래도 한 변이 20 이하라 직사각형은 많아야 44,100개이고 각각 400칸 이하만 살펴보면 되므로, 작은 직사각형부터 모두 계산할 수 있다.

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

const int MAX_N = 1 + 20 + 1;
int grundy[MAX_N][MAX_N][MAX_N][MAX_N];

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

    int h, w;
    cin >> h >> w;

    vector<string> grid(h);
    for (string& s : grid) cin >> s;

    for (int dr = 1; dr <= h; dr++) {
        for (int dc = 1; dc <= w; dc++) {
            for (int sr = 1; sr + dr - 1 <= h; sr++) {
                for (int sc = 1; sc + dc - 1 <= w; sc++) {
                    int er = sr + dr - 1;
                    int ec = sc + dc - 1;

                    vector<int> nxt;

                    for (int r = sr; r <= er; r++) {
                        for (int c = sc; c <= ec; c++) {
                            if (grid[r - 1][c - 1] == 'X') continue;
                            nxt.push_back(grundy[sr][sc][r - 1][c - 1] ^ grundy[sr][c + 1][r - 1][ec] ^
                                          grundy[r + 1][sc][er][c - 1] ^ grundy[r + 1][c + 1][er][ec]);
                        }
                    }

                    grundy[sr][sc][er][ec] = mex(nxt);
                }
            }
        }
    }

    cout << (grundy[1][1][h][w] ? "First" : "Second");
}
```

크기가 0인 직사각형은 전역 배열의 초깃값 0이 그대로 그런디 값이 되므로 따로 처리하지 않았고, `r + 1`과 `c + 1`이 21까지 가서 배열의 크기를 22로 잡았다.

---
