---
title: "[BaekJoon] #31610 - 飴の袋詰め (Drops Packing) [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31610
media_subpath: /assets/img/posts/baekjoon-31610/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31610)
{: .prompt-info }

---

## 1. 아이디어

한 개에 $A$엔인 사탕 $B$개와 $C$엔인 봉지 하나를 사므로 합계는 $A \times B + C$엔이다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int a = Integer.parseInt(br.readLine());
        int b = Integer.parseInt(br.readLine());
        int c = Integer.parseInt(br.readLine());

        System.out.println(a * b + c);
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int a, b, c;
    cin >> a >> b >> c;
    cout << a * b + c;
}
```

```python
import sys

input = sys.stdin.readline

a = int(input())
b = int(input())
c = int(input())
print(a * b + c)
```

---
