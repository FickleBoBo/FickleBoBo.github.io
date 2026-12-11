---
title: "[BaekJoon] #26102 - Card Game [C++]"
date: 2026-12-11
categories: [PS, BaekJoon]
tags:
  [
    "dynamic programming",
    "interval dp",
    "implementation",
    "math",
    "game theory",
    "sprague grundy",
  ]
slug: baekjoon-26102
media_subpath: /assets/img/posts/baekjoon-26102/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/26102)
{: .prompt-info }

---

## 1. 아이디어

격자에 놓인 카드를 번갈아 하나씩 골라 대각선을 따라 이어진 카드를 치우고, 치울 카드가 없는 사람이 지는 게임에서 선공 Alice가 이기는지 구하는 문제다. 방향은 고른 카드의 색이 정하는데, 빨간색은 `/` 방향, 파란색은 `\` 방향, 초록색은 두 방향 모두다.

카드의 색이 무엇이든 치우는 방향은 대각선뿐이므로, 한 수로 사라지는 카드는 모두 행 번호와 열 번호를 더한 값의 홀짝이 같다. 따라서 합이 짝수인 카드들과 홀수인 카드들은 서로 건드릴 수 없는 별개의 게임판이고, 따로 풀 수 있다.

![4×6 격자를 행 번호와 열 번호 합의 홀짝으로 나눠 각각 45도 돌린 그림. 12칸씩이 서로 독립된 게임판 두 개가 된다](split-light.svg){: .light }
![4×6 격자를 행 번호와 열 번호 합의 홀짝으로 나눠 각각 45도 돌린 그림. 12칸씩이 서로 독립된 게임판 두 개가 된다](split-dark.svg){: .dark }

각 게임판은 45도 돌려 카드끼리 맞닿게 붙여 놓으면 다루기 쉬워진다. 대각선이 가로줄과 세로줄이 되어 빨간 카드는 가로줄을, 파란 카드는 세로줄을, 초록 카드는 십자 모양을 치우게 되고, 한 수를 둘 때마다 직사각형 게임판이 더 작은 직사각형 두 개나 네 개로 잘리기 때문이다. 돌린 게임판을 직사각형에 담으면 카드 없는 자리가 생기는데, 고를 수 없는 칸으로 두면 된다. 이런 자리는 줄의 양 끝에만 생기므로 치우는 줄을 중간에서 끊지 않는다.

![돌린 4×5 게임판에서 한 칸을 고른 세 가지 경우. 빨강은 가로줄을 치워 2조각, 파랑은 세로줄을 치워 2조각, 초록은 십자로 치워 4조각으로 나눈다](moves-light.svg){: .light }
![돌린 4×5 게임판에서 한 칸을 고른 세 가지 경우. 빨강은 가로줄을 치워 2조각, 파랑은 세로줄을 치워 2조각, 초록은 십자로 치워 4조각으로 나눈다](moves-dark.svg){: .dark }

카드를 치운 자리에서는 대각선이 끊기므로 잘린 조각끼리는 서로 영향이 없다. 따라서 스프라그-그런디 정리에 따라 잘린 상태의 그런디 값은 각 조각의 그런디 값을 XOR한 것이다. 직사각형 안에서 고를 수 있는 카드마다 이 값을 구해 모았을 때, 거기에 없는 가장 작은 음이 아닌 정수(MEX)가 그 직사각형의 그런디 값이다.

![RRB / GBB로 된 2×3 직사각형에서 여섯 수가 만드는 값이 1, 1, 0, 2, 3, 0이라, 여기에 없는 가장 작은 수 4가 그런디 값이다](grundy-light.svg){: .light }
![RRB / GBB로 된 2×3 직사각형에서 여섯 수가 만드는 값이 1, 1, 0, 2, 3, 0이라, 여기에 없는 가장 작은 수 4가 그런디 값이다](grundy-dark.svg){: .dark }

돌린 게임판은 한 변이 25 이하라 작은 직사각형부터 모두 계산할 수 있다. 마지막으로 두 게임판의 그런디 값을 XOR한 값이 0이 아니면 Alice가 이긴다.

---

## 2. 코드

### 풀이 [C++]

```c++
#include <bits/stdc++.h>
using namespace std;

const int MAX_N = 1 + 25 + 1;
char grid[2][MAX_N][MAX_N];
int grundy[2][MAX_N][MAX_N][MAX_N][MAX_N];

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

    int n, m;
    cin >> n >> m;

    vector<string> tmp(n);
    for (string& s : tmp) cin >> s;

    for (int r = 0; r < n; r++) {
        for (int c = 0; c < m; c++) {
            grid[(r + c) % 2][(r + c) / 2 + 1][(r - c + m - 1) / 2 + 1] = tmp[r][c];
        }
    }

    int len = (n + m) / 2;
    for (int color = 0; color < 2; color++) {
        for (int da = 1; da <= len; da++) {
            for (int db = 1; db <= len; db++) {
                for (int sa = 1; sa + da - 1 <= len; sa++) {
                    for (int sb = 1; sb + db - 1 <= len; sb++) {
                        int ea = sa + da - 1;
                        int eb = sb + db - 1;

                        vector<int> nxt;

                        for (int a = sa; a <= ea; a++) {
                            for (int b = sb; b <= eb; b++) {
                                char op = grid[color][a][b];
                                if (op == '\0') continue;

                                auto& g = grundy[color];
                                if (op == 'R') {
                                    nxt.push_back(g[sa][sb][a - 1][eb] ^ g[a + 1][sb][ea][eb]);
                                } else if (op == 'B') {
                                    nxt.push_back(g[sa][sb][ea][b - 1] ^ g[sa][b + 1][ea][eb]);
                                } else {
                                    nxt.push_back(g[sa][sb][a - 1][b - 1] ^ g[sa][b + 1][a - 1][eb] ^
                                                  g[a + 1][sb][ea][b - 1] ^ g[a + 1][b + 1][ea][eb]);
                                }
                            }
                        }

                        grundy[color][sa][sb][ea][eb] = mex(nxt);
                    }
                }
            }
        }
    }

    cout << (grundy[0][1][1][len][len] ^ grundy[1][1][1][len][len] ? "W" : "L");
}
```

`r - c`는 음수가 될 수 있어 `m - 1`을 더한 뒤 2로 나눠 좌표로 썼다. `grundy`에 양 끝 한 칸씩 여유를 둬서, `a - 1`, `a + 1`, `b - 1`, `b + 1`로 만들어지는 빈 직사각형은 경계 검사 없이 전역 배열의 초깃값 0을 읽게 했다.

---
