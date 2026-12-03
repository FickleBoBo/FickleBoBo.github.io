---
title: "[LeetCode] #242 - Valid Anagram [Java][C++][Python]"
date: 2026-09-11
categories: [PS, LeetCode]
tags: ["data structure", "hash set/map", "string"]
slug: leetcode-242
media_subpath: /assets/img/posts/leetcode-242/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://leetcode.com/problems/valid-anagram/)
{: .prompt-info }

---

## 1. 아이디어

문자열 $t$가 $s$의 글자를 재배열한 것인지 판정하는 문제다. 재배열해서 같아질 수 있다는 것은 글자마다 쓰인 횟수가 같다는 것과 같은 말이므로 글자의 순서는 볼 필요 없이 글자별 횟수만 비교하면 된다. 문자열이 소문자로만 이루어져 길이 26의 배열에 글자별 횟수를 담을 수 있으므로, $s$의 글자마다 해당 칸을 1 올리고 $t$의 글자마다 1 내렸을 때 모든 칸이 0이면 횟수가 같은 것이다.

지문의 Follow-up은 유니코드 글자가 들어올 때를 묻는다. 카운팅 배열은 글자 종류가 적어 글자를 작은 배열의 인덱스로 바꿀 수 있을 때 통하는 방법이라, 유니코드에서는 칸 대부분이 비는 큰 배열이 필요해진다. 대신 등장한 글자만 키로 갖는 맵에 같은 방식으로 세면 되며, 카운팅 맵이 그 방향의 풀이이다. 다만 유니코드 글자를 제대로 세려면 코드 포인트 단위로 읽어야 한다.

---

## 2. 코드

### 풀이 1: 카운팅 배열 [Java][C++][Python]

```java
class Solution {
    public boolean isAnagram(String s, String t) {
        int[] cnt = new int[26];
        for (char c : s.toCharArray()) {
            cnt[c - 'a']++;
        }
        for (char c : t.toCharArray()) {
            cnt[c - 'a']--;
        }

        for (int x : cnt) {
            if (x != 0) return false;
        }

        return true;
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

class Solution {
   public:
    bool isAnagram(string s, string t) {
        vector<int> cnt(26);
        for (char c : s) cnt[c - 'a']++;
        for (char c : t) cnt[c - 'a']--;

        for (int x : cnt) {
            if (x != 0) return false;
        }

        return true;
    }
};
```

```python
from collections import Counter


class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return Counter(s) == Counter(t)
```

26칸 배열 대신 `Counter`를 써서 글자별 횟수 비교를 `==` 한 번으로 줄였다.

---

### 풀이 2: 카운팅 맵 [Java][C++]

```java
import java.util.*;

class Solution {
    public boolean isAnagram(String s, String t) {
        Map<Character, Integer> cnt = new HashMap<>();
        for (char c : s.toCharArray()) {
            cnt.put(c, cnt.getOrDefault(c, 0) + 1);
        }
        for (char c : t.toCharArray()) {
            cnt.put(c, cnt.getOrDefault(c, 0) - 1);
        }

        for (Map.Entry<Character, Integer> e : cnt.entrySet()) {
            if (e.getValue() != 0) return false;
        }

        return true;
    }
}
```

`char`는 UTF-16 코드 단위라 BMP 밖의 글자는 둘로 나뉜다.

```c++
#include <bits/stdc++.h>
using namespace std;

class Solution {
   public:
    bool isAnagram(string s, string t) {
        unordered_map<char, int> cnt;
        for (char c : s) cnt[c]++;
        for (char c : t) cnt[c]--;

        for (auto [_, v] : cnt) {
            if (v != 0) return false;
        }

        return true;
    }
};
```

`char`는 바이트 단위라 이 코드 그대로는 여러 바이트인 글자를 구분하지 못한다.

---
