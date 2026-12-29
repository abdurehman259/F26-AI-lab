import re
from collections import deque


campus_map = {
    "Helpdesk": ["Admin Office", "Library", "IT Support"],
    "Admin Office": ["Helpdesk", "Registration Office", "Finance Office"],
    "Library": ["Helpdesk"],
    "IT Support": ["Helpdesk"],
    "Registration Office": ["Admin Office"],
    "Finance Office": ["Admin Office"]
}

services = {
    "registration": {
        "location": "Registration Office",
        "keywords": ["registration", "enroll", "enrollment", "admission", "course"],
        "response": "Please visit the Registration Office for help with registration and course enrollment."
    },
    "fees": {
        "location": "Finance Office",
        "keywords": ["fee", "fees", "payment", "tuition", "challan"],
        "response": "Please visit the Finance Office for fee and payment assistance."
    },
    "library": {
        "location": "Library",
        "keywords": ["library", "book", "books", "borrow", "return"],
        "response": "Please visit the Library for books, borrowing and return services."
    },
    "technical support": {
        "location": "IT Support",
        "keywords": ["wifi", "internet", "password", "computer", "technical", "login"],
        "response": "Please visit IT Support for help with internet, accounts or technical problems."
    }
}


def clean_and_tokenize(query):
    cleaned = re.sub(r"[^a-zA-Z0-9 ]", " ", query.lower())
    return cleaned.split()


def classify_query(words):
    for topic, details in services.items():
        if any(word in details["keywords"] for word in words):
            return topic
    return None


def find_route(start, destination):
    queue = deque([[start]])
    visited = {start}

    while queue:
        path = queue.popleft()
        current = path[-1]

        if current == destination:
            return path

        for neighbor in campus_map[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])

    return None


def main():
    print("CAMPUS HELPDESK ASSISTANT")
    print("------------------------")
    query = input("Enter your query: ")

    words = clean_and_tokenize(query)
    topic = classify_query(words)

    print("\nCleaned words:", words)

    if topic is None:
        print("Service: Not identified")
        print("Response: Sorry, I could not identify the service. Please contact the campus Helpdesk.")
        return

    destination = services[topic]["location"]
    route = find_route("Helpdesk", destination)

    print("Service:", destination)
    print("Route:", " -> ".join(route))
    print("Response:", services[topic]["response"])


if __name__ == "__main__":
    main()
