---
title: "[BaekJoon] #21867 - Java Bitecode [Java][C++][Python]"
date: 2026-12-12
categories: [PS, BaekJoon]
tags: ["string"]
slug: baekjoon-21867
media_subpath: /assets/img/posts/baekjoon-21867/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/21867)
{: .prompt-info }

---

## 1. 아이디어

코드 $S$에서 `J`, `A`, `V`를 모두 지운 문자열을 구하는 문제로, 글자를 앞에서부터 보며 이 셋이 아닌 글자만 이어 붙이면 된다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringBuilder sb = new StringBuilder();

        br.readLine();
        String s = br.readLine();

        for (char c : s.toCharArray()) {
            if (c == 'J' || c == 'A' || c == 'V') continue;
            sb.append(c);
        }

        if (sb.length() == 0) {
            System.out.println("nojava");
        } else {
            System.out.println(sb);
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

    int n;
    string s;
    cin >> n >> s;

    string res;
    for (char c : s) {
        if (c == 'J' || c == 'A' || c == 'V') continue;
        res += c;
    }

    if (res.empty()) {
        cout << "nojava";
    } else {
        cout << res;
    }
}
```

```python
import sys

input = sys.stdin.readline

input()
s = input().rstrip()

res = "".join(c for c in s if c not in "JAV")
print(res if res else "nojava")
```

---
