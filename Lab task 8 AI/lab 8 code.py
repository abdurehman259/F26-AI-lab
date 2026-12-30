import re

roads = [("Helpdesk", "Admin Block"), ("Helpdesk", "Academic Block"), ("Helpdesk", "Main Gate"),
         ("Admin Block", "Registration Office"), ("Admin Block", "Accounts Office"),
         ("Academic Block", "Library"), ("Main Gate", "Cafeteria")]

graph = {}
for a, b in roads:
    graph.setdefault(a, []).append(b)
    graph.setdefault(b, []).append(a)

keywords = {
    "library": "Library", "book": "Library", "books": "Library",
    "registration": "Registration Office", "register": "Registration Office", "admission": "Registration Office",
    "fee": "Accounts Office", "fees": "Accounts Office", "challan": "Accounts Office",
    "food": "Cafeteria", "cafeteria": "Cafeteria", "canteen": "Cafeteria",
}

replies = {
    "Library": "You can borrow and return books here.",
    "Registration Office": "You can register for courses here.",
    "Accounts Office": "You can submit your fee here.",
    "Cafeteria": "You can get food and drinks here.",
}


def bfs(start, goal):
    parent = {start: None}
    queue = [start]
    for node in queue:
        if node == goal:
            break
        for nxt in graph[node]:
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
    path = []
    while goal:
        path.append(goal)
        goal = parent[goal]
    return path[::-1]


def answer(query):
    words = re.findall(r"[a-z]+", query.lower())
    for word in words:
        if word in keywords:
            place = keywords[word]
            return (f"Cleaned words: {words}\nService: {place}\n"
                    f"Route: {' -> '.join(bfs('Helpdesk', place))}\nResponse: {replies[place]}")
    return (f"Cleaned words: {words}\nService: Not identified\n"
            "Response: Sorry, I did not understand. Ask about library, registration, fee or cafeteria.")


while True:
    query = input("Query (or exit): ")
    if query.strip().lower() == "exit":
        break
    print(answer(query))
