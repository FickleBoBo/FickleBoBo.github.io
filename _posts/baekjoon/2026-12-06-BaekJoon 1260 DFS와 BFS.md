---
title: "[BaekJoon] #1260 - DFS와 BFS [Java][C++][Python]"
date: 2026-12-06
categories: [PS, BaekJoon]
tags: ["graph", "bfs", "dfs"]
slug: baekjoon-1260
media_subpath: /assets/img/posts/baekjoon-1260/
math: true
---

<!-- prettier-ignore -->
> [문제 링크](https://www.acmicpc.net/problem/1260)
{: .prompt-info }

---

## 1. 아이디어

시작 정점 $V$에서 DFS로 탐색한 방문 순서와 BFS로 탐색한 방문 순서를 각각 출력하는 문제다.

방문할 수 있는 정점이 여럿이면 번호가 작은 정점부터 방문해야 하므로, 정점마다 인접한 정점의 목록을 번호 오름차순으로 정렬해 두고 그 순서대로 훑으면 DFS와 BFS 모두 문제가 정한 방문 순서가 된다. 간선이 양방향이라 두 정점의 목록에 서로를 넣고, 두 정점 사이에 간선이 여러 개여도 이미 방문한 정점은 건너뛰므로 같은 정점이 두 번 출력되지 않는다. DFS와 BFS를 이어서 돌리므로 방문 배열은 탐색마다 새로 만든다.

---

## 2. 코드

### 풀이 [Java][C++][Python]

```java
import java.io.*;
import java.util.*;

public class Main {

    static StringBuilder sb = new StringBuilder();
    static List<Integer>[] adj;
    static boolean[] vis;

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer st = new StringTokenizer(br.readLine());

        int n = Integer.parseInt(st.nextToken());
        int m = Integer.parseInt(st.nextToken());
        int k = Integer.parseInt(st.nextToken());

        adj = new ArrayList[1 + n];
        for (int i = 1; i <= n; i++) {
            adj[i] = new ArrayList<>();
        }

        while (m-- > 0) {
            st = new StringTokenizer(br.readLine());
            int u = Integer.parseInt(st.nextToken());
            int v = Integer.parseInt(st.nextToken());
            adj[u].add(v);
            adj[v].add(u);
        }
        for (int i = 1; i <= n; i++) {
            adj[i].sort(Comparator.naturalOrder());
        }

        vis = new boolean[1 + n];
        dfs(k);

        sb.append("\n");

        vis = new boolean[1 + n];
        bfs(k);

        System.out.println(sb);
    }

    static void dfs(int cur) {
        vis[cur] = true;
        sb.append(cur).append(" ");

        for (int nxt : adj[cur]) {
            if (vis[nxt]) continue;
            dfs(nxt);
        }
    }

    static void bfs(int start) {
        Queue<Integer> q = new ArrayDeque<>();
        q.offer(start);

        vis[start] = true;

        while (!q.isEmpty()) {
            int cur = q.poll();
            sb.append(cur).append(" ");

            for (int nxt : adj[cur]) {
                if (vis[nxt]) continue;

                q.offer(nxt);
                vis[nxt] = true;
            }
        }
    }
}
```

```c++
#include <bits/stdc++.h>
using namespace std;

const int MAX_N = 1 + 1000;
vector<int> adj[MAX_N];
bool vis[MAX_N];

void dfs(int cur) {
    vis[cur] = true;
    cout << cur << ' ';

    for (int nxt : adj[cur]) {
        if (vis[nxt]) continue;
        dfs(nxt);
    }
}

void bfs(int start) {
    queue<int> q;
    q.push(start);

    vis[start] = true;

    while (!q.empty()) {
        int cur = q.front();
        q.pop();

        cout << cur << ' ';

        for (int nxt : adj[cur]) {
            if (vis[nxt]) continue;

            q.push(nxt);
            vis[nxt] = true;
        }
    }
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);

    int n, m, k;
    cin >> n >> m >> k;

    while (m--) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    for (int i = 1; i <= n; i++) {
        sort(adj[i].begin(), adj[i].end());
    }

    dfs(k);

    cout << '\n';

    memset(vis, 0, sizeof(vis));
    bfs(k);
}
```

```python
import sys
from collections import deque

input = sys.stdin.readline

sys.setrecursionlimit(10**6)


def dfs(cur):
    vis[cur] = True
    print(cur, end=" ")

    for nxt in adj[cur]:
        if vis[nxt]:
            continue
        dfs(nxt)


def bfs(start):
    q = deque([start])
    vis[start] = True

    while q:
        cur = q.popleft()
        print(cur, end=" ")

        for nxt in adj[cur]:
            if vis[nxt]:
                continue

            q.append(nxt)
            vis[nxt] = True


n, m, k = map(int, input().split())
adj = [[] for _ in range(1 + n)]
for _ in range(m):
    u, v = map(int, input().split())
    adj[u].append(v)
    adj[v].append(u)

for x in adj:
    x.sort()

vis = [False] * (1 + n)
dfs(k)

print()

vis = [False] * (1 + n)
bfs(k)
```

정점이 최대 1,000개라 재귀가 1,000단계까지 깊어질 수 있는데 기본 재귀 한도가 1,000이라, `sys.setrecursionlimit`으로 한도를 올렸다.

---
