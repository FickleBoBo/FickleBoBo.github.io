---
title: "[BaekJoon] #33651 - Vandalism [Java][C++][Python]"
date: 2026-12-13
categories: [PS, BaekJoon]
tags: ["string"]
slug: baekjoon-33651
media_subpath: /assets/img/posts/baekjoon-33651/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/33651)
{: .prompt-info }

---

## 1. 아이디어

`UAPC`에서 지워진 글자를 `UAPC`의 순서대로 출력하는 문제다. $s$는 `UAPC`에서 몇 글자를 지우고 남은 글자의 순서를 유지한 문자열이라고 보장되므로 순서를 맞춰 볼 필요가 없고, `UAPC`의 네 글자가 모두 서로 달라 각 글자가 $s$에 있는지만 보면 된다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringBuilder sb = new StringBuilder();

        String s = br.readLine();

        if (!s.contains("U")) sb.append("U");
        if (!s.contains("A")) sb.append("A");
        if (!s.contains("P")) sb.append("P");
        if (!s.contains("C")) sb.append("C");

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

    string s;
    cin >> s;

    if (!s.contains('U')) cout << 'U';
    if (!s.contains('A')) cout << 'A';
    if (!s.contains('P')) cout << 'P';
    if (!s.contains('C')) cout << 'C';
}
```

`string::contains`는 C++23부터 쓸 수 있다.

```python
import sys

input = sys.stdin.readline

s = input().rstrip()
print("".join(c for c in "UAPC" if c not in s))
```

---
