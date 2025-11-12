import itertools
import time
from collections import Counter

import pandas as pd
from graphviz import Digraph

# Faramawy
file_path = "Horizontal_Format.xlsx"
df = pd.read_excel(file_path)
Alltransactions = []

for i, row in df.iterrows():
    if "items" in df.columns:
        items = str(row["items"]).split(",")
        items = [item.strip() for item in items if item.strip() != ""]
        Alltransactions.append(items)
    else:
        print("error")
        break

print("\nAll Transactions:")
for i, t in enumerate(Alltransactions[:5]):
    print(t)
    Alltransactions[i] = list(set(t))


# Sayed
def build_tree(transactions, minsup):
    # Count item frequencies
    freq = Counter(i for t in transactions for i in t if i)
    freq = {k: v for k, v in freq.items() if v >= minsup}

    root = {}
    for t in transactions:
        items = [i for i in t if i in freq]
        items.sort(key=lambda x: (-freq[x], x))
        cur = root
        for i in items:
            if i not in cur:
                cur[i] = [0, {}]
            cur[i][0] += 1
            cur = cur[i][1]

    return root, freq


# Zeyad
def mine(tree, d, prefix, minsup, res):
    for i, v in d.items():
        new = prefix | {i}
        res[frozenset(new)] = v
        paths = []

        def collect(t, path):
            for k, (c, ch) in t.items():
                if k == i:
                    paths.append(path * c)
                collect(ch, path + [k])

        collect(tree, [])
        sub = [list(filter(lambda x: x != i, p)) for p in paths]
        if sub:
            t2, d2 = build_tree(sub, minsup)
            mine(t2, d2, new, minsup, res)


def print_tree_pretty(tree, prefix=""):
    items = list(tree.items())
    for i, (item, value) in enumerate(items):
        count, children = value
        connector = "└── " if i == len(items) - 1 else "├── "
        print(prefix + connector + f"{item} ({count})")
        extension = "    " if i == len(items) - 1 else "│   "
        print_tree_pretty(children, prefix + extension)


def visualize_fp_tree(tree, graph=None, parent_name="Root"):
    if graph is None:
        graph = Digraph(format="png")
        graph.attr(rankdir="LR")
        graph.attr(
            "node",
            shape="circle",
            style="filled",
            color="lightgrey",
            fontname="Helvetica",
        )
        graph.node("Root", "Root")

    for item, (count, children) in tree.items():
        node_label = f"{item}:{count}"
        node_id = f"{item}_{id(children)}"
        graph.node(node_id, node_label)
        graph.edge(parent_name, node_id)
        visualize_fp_tree(children, graph, node_id)

    return graph


# Medhat
min_sup = 3
root, d = build_tree(Alltransactions, min_sup)
print("\nFP-Tree:\nroot")
print_tree_pretty(root)
graph = visualize_fp_tree(root)
graph.render("fp_tree_horizontal", view=True)

frequentCounts = {}

mine(root, d, set(), min_sup, frequentCounts)
num_of_levels = max(map(len, frequentCounts))
freq_itemsets = [{} for _ in range(num_of_levels)]

for level, itemsets in enumerate(freq_itemsets):
    for itemset, sup in frequentCounts.items():
        if len(itemset) == level + 1:
            item = "".join(sorted(itemset))
            itemsets[item] = sup
    freq_itemsets[level] = dict(
        sorted(itemsets.items(), key=lambda item: item[1], reverse=True)
    )

print("\nFrequent Itemsets: ")
for level, itemsets in enumerate(freq_itemsets):
    print(f"L{level + 1}: {itemsets}")


# Yahia - Association Rules & Strong Rules
minimumConfidence = 0.8
N = len(Alltransactions)


def CalculateSupport(itemset):
    return frequentCounts[itemset] / N


associationRules = []

for itemset, count in frequentCounts.items():
    if len(itemset) < 2:
        continue

    items = list(itemset)

    for i in range(1, len(items)):
        for subset in itertools.combinations(items, i):
            antecedent = frozenset(subset)
            consequent = itemset - antecedent

            if antecedent not in frequentCounts or consequent not in frequentCounts:
                continue

            supportItemset = CalculateSupport(itemset)
            supportAntecedent = CalculateSupport(antecedent)
            supportConsequent = CalculateSupport(consequent)
            confidence = (
                supportItemset / supportAntecedent if supportAntecedent > 0 else 0
            )
            lift = confidence / supportConsequent if supportConsequent > 0 else 0

            rule = {
                "Antecedent": "".join(sorted(antecedent)),
                "Consequent": "".join(sorted(consequent)),
                "Support": supportItemset,
                "Confidence": confidence,
                "Lift": lift,
            }

            associationRules.append(rule)

strongRules = []

for rule in associationRules:
    if rule["Confidence"] >= minimumConfidence:
        strongRules.append(rule)

print("\n================== Association Rules ==================\n")
for i in associationRules:
    print(f"{i['Antecedent']} -> {i['Consequent']}")
    print(f"   Support   : {i['Support']:.4f}")
    print(f"   Confidence: {i['Confidence']:.4f}")
    print(f"   Lift      : {i['Lift']:.4f}")
    print("-----------------------------------------------------")

print("\n================== Strong Rules ==================\n")
for i in strongRules:
    print(f"{i['Antecedent']} -> {i['Consequent']}")
    print(f"   Support   : {i['Support']:.4f}")
    print(f"   Confidence: {i['Confidence']:.4f}")
    print(f"   Lift      : {i['Lift']:.4f}")
    print("-----------------------------------------------------")

# Abdulrahman
min_sups = [2, 3]
min_confs = [0.6, 0.8]
print("\n test diffrent parameter")
for ms in min_sups:
    root, d = build_tree(Alltransactions, ms)
    res = {}
    mine(root, d, set(), ms, res)
    freq = {tuple(sorted(list(k))): v for k, v in res.items()}

    for mc in min_confs:
        start = time.time()
        strong = []
        for items, count in freq.items():
            if len(items) < 2:
                continue
            s_item = count / N
            for r in range(1, len(items)):
                for a in itertools.combinations(items, r):
                    A = tuple(sorted(a))
                    C = tuple(sorted(x for x in items if x not in A))
                    if A in freq and C in freq:
                        supA = freq[A] / N
                        if supA == 0:
                            continue
                        conf = s_item / supA
                        if conf >= mc:
                            supC = freq[C] / N
                            lift = conf / supC if supC > 0 else 0
                            strong.append((conf, A, C, s_item, lift))
        strong.sort(reverse=True)
        print(
            f"\nms={ms}, mc={mc} | strong={
                len(strong)} | time={time.time()-start:.3f}s"
        )
        for i, (conf, A, C, sup, lift) in enumerate(strong[:5], 1):
            print(
                f" {i}. {','.join(A)} -> {','.join(C)
                                          } | sup={sup:.3f} conf={conf:.3f} lift={lift:.3f}"
            )

print("\n Done")
