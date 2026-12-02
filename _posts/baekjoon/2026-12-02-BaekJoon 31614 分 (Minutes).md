---
title: "[BaekJoon] #31614 - 分 (Minutes) [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31614
media_subpath: /assets/img/posts/baekjoon-31614/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31614)
{: .prompt-info }

---

## 1. 아이디어

1시간은 60분이므로 $H$시간 $M$분은 $60H + M$분이다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int h = Integer.parseInt(br.readLine());
        int m = Integer.parseInt(br.readLine());
        System.out.println(h * 60 + m);
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int h, m;
    cin >> h >> m;
    cout << h * 60 + m;
}
```

```python
import sys

input = sys.stdin.readline

h = int(input())
m = int(input())
print(h * 60 + m)
```

---
