import random
from flask import Flask, jsonify, render_template, abort

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Step generators. Each function takes a list of distinct ints and returns a
# list of "step" dicts that fully describe one decision (or automatic action)
# in that algorithm's execution, in the exact order a real run would make
# them. The frontend just walks this list and asks the player to make each
# decision before revealing what actually happens.
# ---------------------------------------------------------------------------

def build_bubble_steps(arr):
    a = arr.copy()
    n = len(a)
    steps = []
    for i in range(n - 1):
        for j in range(n - 1 - i):
            before = a.copy()
            x, y = a[j], a[j + 1]
            correct = "swap" if x > y else "keep"
            if correct == "swap":
                a[j], a[j + 1] = a[j + 1], a[j]
            after = a.copy()
            steps.append({
                "kind": "decision",
                "range": [0, n - 1],
                "highlight": [j, j + 1],
                "prompt": f"Compare {x} and {y}.",
                "options": [
                    {"value": "swap", "label": "Swap them"},
                    {"value": "keep", "label": "Leave them"},
                ],
                "correct": correct,
                "explanation": (
                    f"{x} is greater than {y}, so bubble sort swaps them."
                    if correct == "swap" else
                    f"{x} is not greater than {y}, so they stay put."
                ),
                "arrayBefore": before,
                "arrayAfter": after,
            })
    return steps


def build_selection_steps(arr):
    a = arr.copy()
    n = len(a)
    steps = []
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            before = a.copy()
            old_min_idx = min_idx
            correct = "update" if a[j] < a[min_idx] else "keep"
            if correct == "update":
                min_idx = j
            after = a.copy()
            steps.append({
                "kind": "decision",
                "range": [i, n - 1],
                "highlight": [j, old_min_idx],
                "prompt": f"Running minimum is {a[old_min_idx]}. Compare with {a[j]}.",
                "options": [
                    {"value": "update", "label": f"{a[j]} is the new minimum"},
                    {"value": "keep", "label": f"{a[old_min_idx]} is still the minimum"},
                ],
                "correct": correct,
                "explanation": (
                    f"{a[j]} is smaller, so it becomes the new running minimum."
                    if correct == "update" else
                    f"{a[j]} is not smaller than {a[old_min_idx]}, minimum stays."
                ),
                "arrayBefore": before,
                "arrayAfter": after,
            })
        before = a.copy()
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
        after = a.copy()
        steps.append({
            "kind": "auto",
            "range": [i, n - 1],
            "highlight": [i, min_idx],
            "prompt": f"Place {before[min_idx]} at the front of the unsorted region.",
            "options": [],
            "correct": None,
            "explanation": f"Swap it into position {i + 1} — that slot is now sorted.",
            "arrayBefore": before,
            "arrayAfter": after,
        })
    return steps


def build_insertion_steps(arr):
    a = arr.copy()
    n = len(a)
    steps = []
    for i in range(1, n):
        key = a[i]
        j = i - 1
        slot = i
        while True:
            if j < 0:
                before = a.copy()
                a[slot] = key
                after = a.copy()
                steps.append({
                    "kind": "auto",
                    "range": [0, i],
                    "highlight": [slot],
                    "prompt": f"{key} is smaller than every sorted element before it.",
                    "options": [],
                    "correct": None,
                    "explanation": f"Insert {key} at the very front of the sorted region.",
                    "arrayBefore": before,
                    "arrayAfter": after,
                })
                break
            before = a.copy()
            compare_val = a[j]
            correct = "shift" if compare_val > key else "insert"
            if correct == "shift":
                a[slot] = a[j]
            else:
                a[slot] = key
            after = a.copy()
            steps.append({
                "kind": "decision",
                "range": [0, i],
                "highlight": [j, slot],
                "prompt": f"Key = {key}. Is {compare_val} greater than the key?",
                "options": [
                    {"value": "shift", "label": f"Shift {compare_val} right"},
                    {"value": "insert", "label": f"Insert {key} here"},
                ],
                "correct": correct,
                "explanation": (
                    f"{compare_val} is greater than {key}, so it shifts right to make room."
                    if correct == "shift" else
                    f"{compare_val} is not greater than {key}, so {key} is inserted right after it."
                ),
                "arrayBefore": before,
                "arrayAfter": after,
            })
            if correct == "insert":
                break
            slot = j
            j -= 1
    return steps


def build_quick_steps(arr):
    a = arr.copy()
    n = len(a)
    steps = []

    def partition(low, high):
        pivot = a[high]
        i = low - 1
        for j in range(low, high):
            before = a.copy()
            val = before[j]
            correct = "left" if val <= pivot else "right"
            if correct == "left":
                i += 1
                a[i], a[j] = a[j], a[i]
            after = a.copy()
            steps.append({
                "kind": "decision",
                "range": [low, high],
                "highlight": [j],
                "pivotIndex": high,
                "prompt": f"Pivot = {pivot}. Is {val} less than or equal to the pivot?",
                "options": [
                    {"value": "left", "label": f"Send {val} left"},
                    {"value": "right", "label": f"Send {val} right"},
                ],
                "correct": correct,
                "explanation": (
                    f"{val} ≤ {pivot}, so it belongs in the left partition."
                    if correct == "left" else
                    f"{val} > {pivot}, so it belongs in the right partition."
                ),
                "arrayBefore": before,
                "arrayAfter": after,
            })
        before = a.copy()
        a[i + 1], a[high] = a[high], a[i + 1]
        after = a.copy()
        steps.append({
            "kind": "auto",
            "range": [low, high],
            "highlight": [i + 1, high],
            "pivotIndex": high,
            "prompt": f"Place pivot {pivot} between the two partitions.",
            "options": [],
            "correct": None,
            "explanation": f"Pivot {pivot} is now in its final sorted position.",
            "arrayBefore": before,
            "arrayAfter": after,
        })
        return i + 1

    def quicksort(low, high):
        if low < high:
            p = partition(low, high)
            quicksort(low, p - 1)
            quicksort(p + 1, high)

    quicksort(0, n - 1)
    return steps


def build_merge_steps(arr):
    a = arr.copy()
    n = len(a)
    steps = []

    def merge(low, mid, high):
        left = a[low:mid + 1]
        right = a[mid + 1:high + 1]
        li, ri, k = 0, 0, low
        while li < len(left) and ri < len(right):
            before = a.copy()
            left_val, right_val = left[li], right[ri]
            left_idx, right_idx = low + li, mid + 1 + ri
            correct = "left" if left_val <= right_val else "right"
            if correct == "left":
                a[k] = left_val
                li += 1
            else:
                a[k] = right_val
                ri += 1
            after = a.copy()
            steps.append({
                "kind": "decision",
                "range": [low, high],
                "highlight": [left_idx, right_idx],
                "prompt": f"Compare the fronts of both sorted halves: {left_val} and {right_val}.",
                "options": [
                    {"value": "left", "label": f"Take {left_val} (left half)"},
                    {"value": "right", "label": f"Take {right_val} (right half)"},
                ],
                "correct": correct,
                "explanation": (
                    f"{left_val} ≤ {right_val}, take from the left half first."
                    if correct == "left" else
                    f"{right_val} is smaller, take from the right half first."
                ),
                "arrayBefore": before,
                "arrayAfter": after,
            })
            k += 1
        while li < len(left):
            before = a.copy()
            a[k] = left[li]
            after = a.copy()
            steps.append({
                "kind": "auto",
                "range": [low, high],
                "highlight": [low + li],
                "prompt": "Right half is exhausted.",
                "options": [],
                "correct": None,
                "explanation": f"Copy the rest of the left half over: {left[li]}.",
                "arrayBefore": before,
                "arrayAfter": after,
            })
            li += 1
            k += 1
        while ri < len(right):
            before = a.copy()
            a[k] = right[ri]
            after = a.copy()
            steps.append({
                "kind": "auto",
                "range": [low, high],
                "highlight": [mid + 1 + ri],
                "prompt": "Left half is exhausted.",
                "options": [],
                "correct": None,
                "explanation": f"Copy the rest of the right half over: {right[ri]}.",
                "arrayBefore": before,
                "arrayAfter": after,
            })
            ri += 1
            k += 1

    def mergesort(low, high):
        if low < high:
            mid = (low + high) // 2
            mergesort(low, mid)
            mergesort(mid + 1, high)
            merge(low, mid, high)

    mergesort(0, n - 1)
    return steps


ALGORITHMS = {
    "bubble": {
        "order": 1,
        "title": "Bubble Sort",
        "tagline": "Two neighbors meet, again and again, until none stand out of turn",
        "vows": (
            "Bubble sort takes its array down the aisle one pair at a time. "
            "Each neighboring couple is compared, and whenever the one on the "
            "left outweighs the one on the right, they trade places. After "
            "enough passes down the row, the largest values have drifted to "
            "the end and the array stands in order."
        ),
        "complexity": "O(n²) time · O(1) space",
        "builder": build_bubble_steps,
        "decision_label": "swap or keep",
    },
    "selection": {
        "order": 2,
        "title": "Selection Sort",
        "tagline": "At every turn, the smallest hand is chosen first",
        "vows": (
            "Selection sort walks the unsorted portion of the array once per "
            "round, keeping a running record of the smallest value it has "
            "seen. Once it reaches the end, that minimum is escorted to the "
            "front of the unsorted region, and the search begins again on "
            "what remains."
        ),
        "complexity": "O(n²) time · O(1) space",
        "builder": build_selection_steps,
        "decision_label": "new minimum or not",
    },
    "insertion": {
        "order": 3,
        "title": "Insertion Sort",
        "tagline": "Each newcomer finds their rightful place among those already settled",
        "vows": (
            "Insertion sort grows a sorted procession one element at a time. "
            "Each new value is held up against the sorted guests already "
            "seated, shifting them aside until it finds the exact spot where "
            "it belongs, then takes its place."
        ),
        "complexity": "O(n²) time · O(1) space",
        "builder": build_insertion_steps,
        "decision_label": "shift or insert",
    },
    "quick": {
        "order": 4,
        "title": "Quick Sort",
        "tagline": "One pivot divides the room into two parties",
        "vows": (
            "Quick sort chooses a pivot and asks every other value a single "
            "question: are you smaller or larger than me? Those smaller "
            "gather to the left, those larger to the right, and the pivot "
            "takes its place between them. The same question is then asked "
            "again within each side, until everyone has settled."
        ),
        "complexity": "O(n log n) average time · O(log n) space",
        "builder": build_quick_steps,
        "decision_label": "left or right of pivot",
    },
    "merge": {
        "order": 5,
        "title": "Merge Sort",
        "tagline": "Two sorted halves are woven back into one",
        "vows": (
            "Merge sort first splits the array in half, again and again, "
            "until each piece stands alone. Then it weaves them back "
            "together: comparing the front of each sorted half and always "
            "taking the smaller one first, until both halves are fully "
            "merged into a single sorted line."
        ),
        "complexity": "O(n log n) time · O(n) space",
        "builder": build_merge_steps,
        "decision_label": "take left or right",
    },
}

ORDERED_KEYS = sorted(ALGORITHMS.keys(), key=lambda k: ALGORITHMS[k]["order"])


def next_key(key):
    idx = ORDERED_KEYS.index(key)
    return ORDERED_KEYS[idx + 1] if idx + 1 < len(ORDERED_KEYS) else None


def random_array(size=7, low=2, high=60):
    return random.sample(range(low, high), size)


@app.route("/")
def home():
    cards = [
        {"key": k, **{kk: vv for kk, vv in v.items() if kk != "builder"}}
        for k, v in sorted(ALGORITHMS.items(), key=lambda kv: kv[1]["order"])
    ]
    return render_template("home.html", cards=cards)


@app.route("/concept/<key>")
def concept(key):
    if key not in ALGORITHMS:
        abort(404)
    algo = ALGORITHMS[key]
    return render_template("concept.html", key=key, algo=algo)


@app.route("/play/<key>")
def play(key):
    if key not in ALGORITHMS:
        abort(404)
    algo = ALGORITHMS[key]
    nxt = next_key(key)
    return render_template("round.html", key=key, algo=algo, next_key=nxt)


@app.route("/api/steps/<key>")
def api_steps(key):
    if key not in ALGORITHMS:
        abort(404)
    arr = random_array()
    steps = ALGORITHMS[key]["builder"](arr)
    decisions = sum(1 for s in steps if s["kind"] == "decision")
    return jsonify({
        "title": ALGORITHMS[key]["title"],
        "initialArray": arr,
        "steps": steps,
        "totalDecisions": decisions,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5001)
