"""
Personal Expense Tracker
A Python console application (AI Lab Project)
"""

from datetime import datetime
import math

# Tuple: fixed category names
CATEGORIES = ("Food", "Transport", "Shopping", "Bills", "Education", "Other")

# List of dictionaries: expense records (sample data)
expenses = [
    {"id": 1, "description": "Lunch", "amount": 450.0, "category": "Food", "date": "2026-12-01"},
    {"id": 2, "description": "Bus fare", "amount": 100.0, "category": "Transport", "date": "2026-12-02"},
    {"id": 3, "description": "Notebook", "amount": 250.0, "category": "Education", "date": "2026-12-03"},
    {"id": 4, "description": "Internet bill", "amount": 2000.0, "category": "Bills", "date": "2026-12-05"},
]
monthly_budget = 10000.0
next_id = 5


# ---------- Input validation ----------
def get_amount(prompt):
    while True:
        try:
            value = float(input(prompt))
            if math.isfinite(value) and value > 0:
                return value
            print("Amount 0 se zyada honi chahiye.")
        except ValueError:
            print("Galat amount. Sirf number likhein.")


def get_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("Ye khali nahi ho sakta.")


def get_category():
    for number, name in enumerate(CATEGORIES, 1):
        print(f"  {number}. {name}")
    while True:
        choice = input("Category number: ").strip()
        if choice in [str(n) for n in range(1, len(CATEGORIES) + 1)]:
            return CATEGORIES[int(choice) - 1]
        print("Galat choice.")


def get_date():
    while True:
        text = input("Date YYYY-MM-DD (Enter = aaj): ").strip()
        if not text:
            return datetime.now().strftime("%Y-%m-%d")
        try:
            return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("Galat date. Example: 2026-12-27")


# ---------- Expense operations ----------
def show_records(records):
    if not records:
        print("Koi record nahi mila.")
        return
    print(f"\n{'ID':<5}{'Date':<13}{'Category':<12}{'Amount':>12}  Description")
    print("-" * 62)
    for e in records:
        print(f"{e['id']:<5}{e['date']:<13}{e['category']:<12}{e['amount']:>12.2f}  {e['description']}")


def add_expense():
    global next_id
    expense = {
        "id": next_id,
        "description": get_text("Description: "),
        "amount": get_amount("Amount (Rs): "),
        "category": get_category(),
        "date": get_date(),
    }
    expenses.append(expense)
    next_id += 1
    print(f"Expense add ho gaya (ID {expense['id']}).")


def search_expense():
    term = get_text("ID, description, category ya date likhein: ").lower()
    if term.isdigit():
        results = [e for e in expenses if e["id"] == int(term)]
    else:
        results = [e for e in expenses
                   if term in e["description"].lower()
                   or term in e["category"].lower()
                   or term in e["date"]]
    show_records(results)


def delete_expense():
    show_records(expenses)
    text = input("Delete karne wali ID: ").strip()
    for e in expenses:
        if str(e["id"]) == text:
            expenses.remove(e)
            print("Expense delete ho gaya.")
            return
    print("Ye ID mojood nahi.")


def unique_categories():
    categories = {e["category"] for e in expenses}  # Set
    if not categories:
        print("Koi category nahi.")
    for name in sorted(categories):
        print("-", name)


# ---------- Budget ----------
def set_budget():
    global monthly_budget
    monthly_budget = get_amount("Monthly budget (Rs): ")
    print("Budget save ho gaya.")


def total_spent():
    return sum(e["amount"] for e in expenses)


def budget_used():
    return total_spent() / monthly_budget * 100


def budget_summary():
    print(f"\nBudget      : Rs {monthly_budget:.2f}")
    print(f"Total spent : Rs {total_spent():.2f}")
    print(f"Remaining   : Rs {monthly_budget - total_spent():.2f}")
    print(f"Budget used : {budget_used():.1f}%")

    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    print("\nCategory-wise total:")
    for name, amount in totals.items():
        print(f"  {name:<12} Rs {amount:.2f}")


# ---------- Decision Tree ----------
def classify_spending(percent):
    if percent > 100:
        return "Over Budget"
    else:
        if percent >= 80:
            return "Near Limit"
        else:
            return "Within Budget"


# ---------- Forward Chaining ----------
def forward_chaining():
    facts = {classify_spending(budget_used())}
    if expenses:
        totals = {}
        for e in expenses:
            totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
        top = max(totals, key=totals.get)
        if totals[top] > total_spent() * 0.5:
            facts.add("One Category High")

    # Rules: (conditions, new fact)
    rules = [
        ({"Over Budget"}, "Stop Extra Spending"),
        ({"Near Limit"}, "Spend Carefully"),
        ({"Within Budget"}, "Can Save"),
        ({"One Category High"}, "Review Top Category"),
        ({"Stop Extra Spending", "One Category High"}, "Cut Top Category"),
    ]
    changed = True
    while changed:
        changed = False
        for conditions, result in rules:
            if conditions <= facts and result not in facts:
                facts.add(result)
                changed = True

    messages = {
        "Stop Extra Spending": "Budget cross ho gaya. Ghair zaroori kharch rok dein.",
        "Spend Carefully": "Budget limit qareeb hai. Soch samajh kar kharch karein.",
        "Can Save": "Spending control mein hai. Baqi raqam save kar sakte hain.",
        "Review Top Category": "Aadhe se zyada kharch ek category mein hai, usay check karein.",
        "Cut Top Category": "Sab se pehle apni sab se mehngi category kam karein.",
    }
    print(f"\nStatus: {classify_spending(budget_used())} ({budget_used():.1f}%)")
    for fact, message in messages.items():
        if fact in facts:
            print("Advice:", message)


# ---------- Backward Chaining ----------
def prove(goal, rules, facts):
    """Goal se peeche ja kar check karo ke conditions true hain ya nahi."""
    if goal in facts:
        return True
    if goal in rules:
        return all(prove(sub_goal, rules, facts) for sub_goal in rules[goal])
    return False


def goal_checking():
    facts = set()
    if monthly_budget > 0:
        facts.add("budget_set")
    if total_spent() <= monthly_budget:
        facts.add("spent_within_limit")

    rules = {"within_budget": ["budget_set", "spent_within_limit"]}

    print("\nGoal: Kya kharch monthly budget ke andar hai?")
    if prove("within_budget", rules, facts):
        print("Haan. Budget exceed nahi hua.")
    else:
        print(f"Nahi. Budget Rs {total_spent() - monthly_budget:.2f} se exceed ho gaya.")


# ---------- Graph: BFS and DFS ----------
def build_graph():
    graph = {"Expenses": []}
    for e in expenses:
        category = e["category"]
        if category not in graph:
            graph[category] = []
            graph["Expenses"].append(category)
        graph[category].append(f"#{e['id']} {e['description']}")
    return graph


def bfs(graph, start):
    visited, queue = [], [start]
    while queue:
        node = queue.pop(0)
        if node not in visited:
            visited.append(node)
            queue.extend(graph.get(node, []))
    return visited


def dfs(graph, start):
    visited, stack = [], [start]
    while stack:
        node = stack.pop()
        if node not in visited:
            visited.append(node)
            stack.extend(reversed(graph.get(node, [])))
    return visited


def category_graph():
    graph = build_graph()
    print("\nBFS:", " -> ".join(bfs(graph, "Expenses")))
    print("\nDFS:", " -> ".join(dfs(graph, "Expenses")))


# ---------- Menu ----------
def main():
    while True:
        print("""
========== PERSONAL EXPENSE TRACKER ==========
 1. Add Expense
 2. View Expenses
 3. Search Expense
 4. Delete Expense
 5. Unique Categories
 6. Set Monthly Budget
 7. Budget Summary
 8. Spending Advice
 9. Goal Checking
10. Category Graph (BFS/DFS)
 0. Exit""")
        choice = input("Choice: ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            show_records(expenses)
        elif choice == "3":
            search_expense()
        elif choice == "4":
            delete_expense()
        elif choice == "5":
            unique_categories()
        elif choice == "6":
            set_budget()
        elif choice == "7":
            budget_summary()
        elif choice == "8":
            forward_chaining()
        elif choice == "9":
            goal_checking()
        elif choice == "10":
            category_graph()
        elif choice == "0":
            print("Allah Hafiz!")
            break
        else:
            print("Galat choice. 0 se 10 tak number likhein.")


if __name__ == "__main__":
    main()
