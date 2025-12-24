# algorithm.py

def push_relabel_max_flow(network) -> int:

    graph = network.get_graph()
    source = network.get_source()
    sink = network.get_sink()
    n = network.get_vertex_count()

    # инициализация остаточной сети
    residual = {}
    for u in range(n):
        residual[u] = {}
        for v in range(n):
            residual[u][v] = 0

    # заполняем остаточную сеть данными из исходного графа
    for u in graph:
        for v, cap in graph[u].items():
            residual[u][v] = cap

    # массивы высот и избытков потока
    height = [0] * n      # высота каждой вершины
    excess = [0] * n      # избыток потока в каждой вершине

    # строим список соседей для быстрого обхода
    adj = [set() for _ in range(n)]
    for u in graph:
        for v in graph[u]:
            adj[u].add(v)
            adj[v].add(u)

    # инициализация: высота истока = n
    height[source] = n

    # начальное проталкивание потока из истока ко всем соседям
    for v in adj[source]:
        if residual[source][v] > 0:
            flow_amount = residual[source][v]
            residual[source][v] -= flow_amount
            residual[v][source] += flow_amount
            excess[v] += flow_amount
            excess[source] -= flow_amount

    # список активных вершин (у которых есть избыток, кроме истока и стока)
    active = []
    for i in range(n):
        if i != source and i != sink and excess[i] > 0:
            active.append(i)

    # проталкивание потока (макс из всех возможных)
    def push(u, v):
        send = min(excess[u], residual[u][v])
        if send == 0 or height[u] <= height[v]:
            return False  # проталкивание невозможно
        residual[u][v] -= send
        residual[v][u] += send
        excess[u] -= send
        excess[v] += send
        return True

    # подъём вершины
    def relabel(u):
        min_height = float('inf')
        for v in adj[u]:
            if residual[u][v] > 0:
                min_height = min(min_height, height[v])
        if min_height < float('inf'):
            height[u] = min_height + 1
        return min_height != float('inf')

    # основной цикл
    while active:
        u = active.pop(0)
        if excess[u] == 0:
            continue

        pushed = False
        for v in adj[u]:
            if residual[u][v] > 0 and height[u] == height[v] + 1:
                if push(u, v):
                    pushed = True
                    # если v стала активной и не является источником/стоком — добавляем в очередь
                    if v != source and v != sink and excess[v] > 0:
                        active.append(v)
                    if excess[u] == 0:
                        break

        # если не удалось протолкнуть — поднимаем вершину
        if excess[u] > 0:
            if relabel(u):
                active.insert(0, u)

    # поток, пришедший в сток, равен избытку в стоке
    return excess[sink]