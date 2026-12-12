---
title: "[BaekJoon] #28702 - FizzBuzz [Java][C++][Python]"
date: 2026-12-12
categories: [PS, BaekJoon]
tags: ["math"]
slug: baekjoon-28702
media_subpath: /assets/img/posts/baekjoon-28702/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/28702)
{: .prompt-info }

---

## 1. 아이디어

연속으로 출력된 세 문자열 다음에 올 문자열을 구하는 문제다. 연속한 세 수 중 3의 배수는 하나뿐이고 나머지 둘은 차이가 1 또는 2라서 둘 다 5의 배수일 수 없으므로, 세 문자열 중 적어도 하나는 3의 배수도 5의 배수도 아니어서 수가 그대로 출력된 것이다. 그런 수가 여럿이어도 어느 것으로 세어도 같은 수가 나오므로 앞에서부터 처음 찾은 수에 그 위치에 따라 3(첫 번째), 2(두 번째), 1(세 번째)을 더하면 다음 수가 되고, 이 다음 수에 FizzBuzz 규칙을 그대로 적용하면 된다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        String s1 = br.readLine();
        String s2 = br.readLine();
        String s3 = br.readLine();

        int res = 0;
        if (Character.isDigit(s1.charAt(0))) {
            res = Integer.parseInt(s1) + 3;
        } else if (Character.isDigit(s2.charAt(0))) {
            res = Integer.parseInt(s2) + 2;
        } else {
            res = Integer.parseInt(s3) + 1;
        }

        if (res % 3 == 0 && res % 5 == 0) {
            System.out.println("FizzBuzz");
        } else if (res % 3 == 0) {
            System.out.println("Fizz");
        } else if (res % 5 == 0) {
            System.out.println("Buzz");
        } else {
            System.out.println(res);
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

    string s1, s2, s3;
    cin >> s1 >> s2 >> s3;

    int res = 0;
    if (isdigit(s1[0])) {
        res = stoi(s1) + 3;
    } else if (isdigit(s2[0])) {
        res = stoi(s2) + 2;
    } else {
        res = stoi(s3) + 1;
    }

    if (res % 3 == 0 && res % 5 == 0) {
        cout << "FizzBuzz";
    } else if (res % 3 == 0) {
        cout << "Fizz";
    } else if (res % 5 == 0) {
        cout << "Buzz";
    } else {
        cout << res;
    }
}
```

```python
import sys

input = sys.stdin.readline

s1 = input().rstrip()
s2 = input().rstrip()
s3 = input().rstrip()

if s1[0].isdigit():
    res = int(s1) + 3
elif s2[0].isdigit():
    res = int(s2) + 2
else:
    res = int(s3) + 1

if res % 3 == 0 and res % 5 == 0:
    print("FizzBuzz")
elif res % 3 == 0:
    print("Fizz")
elif res % 5 == 0:
    print("Buzz")
else:
    print(res)
```

---
