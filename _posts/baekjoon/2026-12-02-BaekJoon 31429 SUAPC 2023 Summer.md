---
title: "[BaekJoon] #31429 - SUAPC 2023 Summer [Java][C++][Python]"
date: 2026-12-02
categories: [PS, BaekJoon]
tags: ["warm up"]
slug: baekjoon-31429
media_subpath: /assets/img/posts/baekjoon-31429/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/31429)
{: .prompt-info }

---

## 1. 아이디어

SUAPC 2023 Summer에서 $N$등 팀이 푼 문제 수와 페널티 합을 출력하는 문제다. 입력은 순위뿐이고 순위별 값은 지문의 스코어보드 그림에서 읽어야 하는데, $N$이 11까지라 11개 순위의 값을 옮겨 적고 $N$에 맞는 것을 출력하면 된다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        int n = Integer.parseInt(br.readLine());

        if (n == 1) {
            System.out.println("12 1600");
        } else if (n == 2) {
            System.out.println("11 894");
        } else if (n == 3) {
            System.out.println("11 1327");
        } else if (n == 4) {
            System.out.println("10 1311");
        } else if (n == 5) {
            System.out.println("9 1004");
        } else if (n == 6) {
            System.out.println("9 1178");
        } else if (n == 7) {
            System.out.println("9 1357");
        } else if (n == 8) {
            System.out.println("8 837");
        } else if (n == 9) {
            System.out.println("7 1055");
        } else if (n == 10) {
            System.out.println("6 556");
        } else {
            System.out.println("6 773");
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
    cin >> n;

    if (n == 1) {
        cout << "12 1600";
    } else if (n == 2) {
        cout << "11 894";
    } else if (n == 3) {
        cout << "11 1327";
    } else if (n == 4) {
        cout << "10 1311";
    } else if (n == 5) {
        cout << "9 1004";
    } else if (n == 6) {
        cout << "9 1178";
    } else if (n == 7) {
        cout << "9 1357";
    } else if (n == 8) {
        cout << "8 837";
    } else if (n == 9) {
        cout << "7 1055";
    } else if (n == 10) {
        cout << "6 556";
    } else {
        cout << "6 773";
    }
}
```

```python
import sys

input = sys.stdin.readline

n = int(input())
if n == 1:
    print("12 1600")
elif n == 2:
    print("11 894")
elif n == 3:
    print("11 1327")
elif n == 4:
    print("10 1311")
elif n == 5:
    print("9 1004")
elif n == 6:
    print("9 1178")
elif n == 7:
    print("9 1357")
elif n == 8:
    print("8 837")
elif n == 9:
    print("7 1055")
elif n == 10:
    print("6 556")
else:
    print("6 773")
```

---
