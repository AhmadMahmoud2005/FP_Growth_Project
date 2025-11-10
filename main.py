from collections import Counter

import pandas as pd

# Faramawy
file_path = "Horizontal_Format.xlsx"
# علشان اختلاف الحروف df.columns = df.columns.str.lower()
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
def build_tree(trans, minsup):
    d = Counter(i for t in trans for i in t if i)  # عد كل العناصر
    d = {k: v for k, v in d.items() if v >= minsup}  # شيل العناصر القليلة
    root = {}  # الجذرroot = شجرة فاضية
    for t in trans:
        items = [i for i in sorted(t, key=lambda x: -d.get(x, 0)) if i in d]
        cur = root
        for i in items:
            cur[i] = cur.get(i, [0, {}])
            cur[i][0] += 1
            cur = cur[i][1]
    return root, d


# Zeyad
def mine(tree, d, prefix, minsup, res):
    for i, v in d.items():
        new = prefix | {i}  # بيضيف للمجموعة الحالية
        # بيخزن المجموعة (L1,L2,L3,وكدا) في res ك forzenset علشان متتغيرش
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


# Medhat
min_sup = 3
root, d = build_tree(Alltransactions, min_sup)
res = {}

mine(root, d, set(), min_sup, res)
num_of_levels = max(map(len, res))
freq_itemsets = [{} for _ in range(num_of_levels)]

for level, itemsets in enumerate(freq_itemsets):
    for itemset, sup in res.items():
        if len(itemset) == level + 1:
            item = "".join(sorted(itemset))
            itemsets[item] = sup
    freq_itemsets[level] = dict(
        sorted(itemsets.items(), key=lambda item: item[1], reverse=True)
    )

print("\nFrequent Itemsets: ")
for level, itemsets in enumerate(freq_itemsets):
    print(f"L{level + 1}: {itemsets}")


# Yehia
