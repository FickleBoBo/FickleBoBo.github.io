---
title: "[BaekJoon] #31450 - Everyone is a winner [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31450
media_subpath: /assets/img/posts/baekjoon-31450/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31450)
{: .prompt-info }

---

## 1. 아이디어

메달 $M$개를 모두 나눠 주면서 아이 $K$명이 같은 개수씩 받을 수 있는 것은 $M$이 $K$로 나누어떨어질 때다.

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

        int m = Integer.parseInt(st.nextToken());
        int k = Integer.parseInt(st.nextToken());

        System.out.println(m % k == 0 ? "Yes" : "No");
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int m, k;
    cin >> m >> k;
    cout << (m % k == 0 ? "Yes" : "No");
}
```

```python
import sys

input = sys.stdin.readline

m, k = map(int, input().split())
print("Yes" if m % k == 0 else "No")
```

---
