---
title: "[BaekJoon] #33165 - 徒競走 (Footrace) [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-33165
media_subpath: /assets/img/posts/baekjoon-33165/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/33165)
{: .prompt-info }

---

## 1. 아이디어

초속 $V$m로 $T$초 동안 달린 거리는 $V \times T$m다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int t = Integer.parseInt(br.readLine());
        int v = Integer.parseInt(br.readLine());
        System.out.println(t * v);
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int t, v;
    cin >> t >> v;
    cout << t * v;
}
```

```python
import sys

input = sys.stdin.readline

t = int(input())
v = int(input())
print(t * v)
```

---
