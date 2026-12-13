---
title: "[BaekJoon] #4562 - No Brainer [Java][C++][Python]"
date: 2026-12-11
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-4562
media_subpath: /assets/img/posts/baekjoon-4562/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/4562)
{: .prompt-info }

---

## 1. 아이디어

좀비가 먹는 뇌의 수 $X$가 살아남는 데 필요한 수 $Y$ 이상이면 `MMM BRAINS`, 아니면 `NO BRAINS`를 출력하는 문제다.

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

        int n = Integer.parseInt(br.readLine());
        while (n-- > 0) {
            StringTokenizer st = new StringTokenizer(br.readLine());
            int x = Integer.parseInt(st.nextToken());
            int y = Integer.parseInt(st.nextToken());
            sb.append(x >= y ? "MMM BRAINS\n" : "NO BRAINS\n");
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

    int n;
    cin >> n;

    while (n--) {
        int x, y;
        cin >> x >> y;
        cout << (x >= y ? "MMM BRAINS\n" : "NO BRAINS\n");
    }
}
```

```python
import sys

input = sys.stdin.readline

n = int(input())
for _ in range(n):
    x, y = map(int, input().split())
    print("MMM BRAINS" if x >= y else "NO BRAINS")
```

---
