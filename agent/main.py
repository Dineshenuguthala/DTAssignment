import json

# Load tree
with open("../tree/reflection-tree.json") as f:
    data = json.load(f)

nodes = {node["id"]: node for node in data["nodes"]}

state = {
    "answers": {},
    "axis1": {"victor": 0, "victim": 0},
    "axis2": {"contribution": 0, "entitlement": 0},
    "axis3": {"self": 0, "team": 0, "wide": 0}
}

def apply_signal(signal):
    if not signal:
        return
    axis, value = signal.split(":")
    if axis in state:
        state[axis][value] += 1

def get_dominant(axis):
    return max(state[axis], key=state[axis].get)

def run():
    current = "START"

    while True:
        node = nodes[current]

        print("\n" + node.get("text", ""))

        if node["type"] == "question":
            options = node["options"]

            for i, opt in enumerate(options):
                print(f"{i+1}. {opt}")

            choice = int(input("Choose: ")) - 1
            answer = options[choice]

            state["answers"][current] = answer

            apply_signal(node.get("signal"))

            # go to decision node
            next_node = None
            for n in nodes.values():
                if n.get("parentId") == current:
                    next_node = n["id"]
                    break

            current = next_node

        elif node["type"] == "decision":
            prev_answer = list(state["answers"].values())[-1]

            for rule in node["rules"]:
                if prev_answer in rule["if"]:
                    current = rule["goTo"]
                    break

        elif node["type"] in ["reflection", "bridge"]:
            apply_signal(node.get("signal"))

            current = node.get("target") or find_child(current)

        elif node["type"] == "summary":
            axis1 = get_dominant("axis1")
            axis2 = get_dominant("axis2")
            axis3 = get_dominant("axis3")

            text = node["text"]
            text = text.replace("{axis1.dominant}", axis1)
            text = text.replace("{axis2.dominant}", axis2)
            text = text.replace("{axis3.dominant}", axis3)

            print("\n" + text)

            current = "END"

        elif node["type"] == "end":
            print("\nSession complete.")
            break

        else:
            current = find_child(current)

def find_child(parent):
    for n in nodes.values():
        if n.get("parentId") == parent:
            return n["id"]
    return None

if __name__ == "__main__":
    run()