---
title: "[BaekJoon] #31654 - Adding Trouble [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31654
media_subpath: /assets/img/posts/baekjoon-31654/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31654)
{: .prompt-info }

---

## 1. 아이디어

$A + B = C$인지 확인해 맞으면 `correct!`, 틀리면 `wrong!`을 출력한다. $A$, $B$의 절댓값이 $10^9$ 이하라 합은 32비트 정수 범위를 넘지 않는다.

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

        int a = Integer.parseInt(st.nextToken());
        int b = Integer.parseInt(st.nextToken());
        int c = Integer.parseInt(st.nextToken());

        if (a + b == c) {
            System.out.println("correct!");
        } else {
            System.out.println("wrong!");
        }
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

    if (a + b == c) {
        cout << "correct!";
    } else {
        cout << "wrong!";
    }
}
```

```python
import sys

input = sys.stdin.readline

a, b, c = map(int, input().split())
print("correct!" if a + b == c else "wrong!")
```

---
