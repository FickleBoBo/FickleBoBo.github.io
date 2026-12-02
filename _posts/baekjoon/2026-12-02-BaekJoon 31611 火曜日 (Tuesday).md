---
title: "[BaekJoon] #31611 - 火曜日 (Tuesday) [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31611
media_subpath: /assets/img/posts/baekjoon-31611/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31611)
{: .prompt-info }

---

## 1. 아이디어

일요일인 오늘부터 $X$일 뒤가 화요일인지 판별하는 문제다. 요일은 7일마다 반복되고 화요일은 일요일의 이틀 뒤이므로, $X$를 7로 나눈 나머지가 2인지 확인하면 된다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int x = Integer.parseInt(br.readLine());
        System.out.println(x % 7 == 2 ? 1 : 0);
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int x;
    cin >> x;
    cout << (x % 7 == 2);
}
```

`bool`은 `cout`에서 1과 0으로 출력되므로 비교 결과를 그대로 출력했다. `<<`의 우선순위가 `==`보다 높아 비교식을 괄호로 감쌌다.

```python
import sys

input = sys.stdin.readline

x = int(input())
print(int(x % 7 == 2))
```

비교 결과를 그대로 출력하면 `True`, `False`가 되므로 `int`를 씌워 1과 0으로 바꿨다.

---
