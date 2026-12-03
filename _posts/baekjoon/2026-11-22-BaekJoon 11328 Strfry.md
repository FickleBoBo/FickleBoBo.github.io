---
title: "[BaekJoon] #11328 - Strfry [Java][C++][Python]"
date: 2026-11-22
categories: [PS, BaekJoon]
tags: ["string"]
slug: baekjoon-11328
media_subpath: /assets/img/posts/baekjoon-11328/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/11328)
{: .prompt-info }

---

## 1. 아이디어

첫 번째 문자열의 문자를 재배열해 두 번째 문자열을 만들 수 있는지, 곧 두 문자열이 애너그램인지 판정하는 문제다. 애너그램이려면 문자마다 나온 횟수가 모두 같아야 하고, 반대로 횟수가 모두 같으면 재배열로 만들 수 있다. 소문자가 26종뿐이라 크기 26의 배열을 두고 첫 번째 문자열의 문자마다 해당 칸에 1을 더하고 두 번째 문자열의 문자마다 1을 빼서 26칸이 모두 0이면 가능하다. 두 문자열을 각각 정렬한 결과는 문자별 횟수가 모두 같으면 일치하고 하나라도 다르면 달라지므로, 정렬해서 비교해도 같은 판정이다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;
import java.util.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        BufferedWriter bw = new BufferedWriter(new OutputStreamWriter(System.out));

        int t = Integer.parseInt(br.readLine());
        while (t-- > 0) {
            StringTokenizer st = new StringTokenizer(br.readLine());

            int[] cnt = new int[26];
            for (char c : st.nextToken().toCharArray()) {
                cnt[c - 'a']++;
            }
            for (char c : st.nextToken().toCharArray()) {
                cnt[c - 'a']--;
            }

            boolean flag = true;
            for (int x : cnt) {
                if (x != 0) {
                    flag = false;
                    break;
                }
            }

            bw.write(flag ? "Possible\n" : "Impossible\n");
        }

        bw.flush();
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int t;
    cin >> t;

    while (t--) {
        string s1, s2;
        cin >> s1 >> s2;

        vector<int> cnt(26);
        for (char c : s1) cnt[c - 'a']++;
        for (char c : s2) cnt[c - 'a']--;

        bool flag = true;
        for (int x : cnt) {
            if (x != 0) {
                flag = false;
                break;
            }
        }

        cout << (flag ? "Possible\n" : "Impossible\n");
    }
}
```

```python
import sys

input = sys.stdin.readline

n = int(input())
for _ in range(n):
    a, b = input().split()
    print("Possible" if sorted(a) == sorted(b) else "Impossible")
```

---
