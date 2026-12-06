---
title: "[BaekJoon] #35423 - SciComLove (2026) [Java][C++][Python]"
date: 2026-12-06
categories: [PS, BaekJoon]
tags: ["string"]
slug: baekjoon-35423
media_subpath: /assets/img/posts/baekjoon-35423/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/35423)
{: .prompt-info }

---

## 1. 아이디어

원래 문자열 $S$는 `SciCom`을 $x$번, `Love`를 $y$번 이어 붙인 것이므로 섞인 문자열에서 $x$와 $y$만 알면 복원할 수 있다. 문자 `S`는 `SciCom`에만 한 번씩, 문자 `L`은 `Love`에만 한 번씩 있으므로, 섞인 문자열에서 `S`가 나온 횟수가 $x$이고 `L`이 나온 횟수가 $y$이다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int cntS = 0, cntL = 0;
        for (char c : br.readLine().toCharArray()) {
            if (c == 'S') {
                cntS++;
            } else if (c == 'L') {
                cntL++;
            }
        }

        System.out.println("SciCom".repeat(cntS) + "Love".repeat(cntL));
    }
}
```

`repeat`로 루프 없이 `SciCom`과 `Love`를 필요한 횟수만큼 이어 붙였다. `repeat`는 Java 11부터 쓸 수 있다.

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    string s;
    cin >> s;

    int cntS = count(s.begin(), s.end(), 'S');
    int cntL = count(s.begin(), s.end(), 'L');

    for (int i = 0; i < cntS; i++) cout << "SciCom";
    for (int i = 0; i < cntL; i++) cout << "Love";
}
```

```python
import sys

input = sys.stdin.readline

s = input().rstrip()
print("SciCom" * s.count("S") + "Love" * s.count("L"))
```

---
