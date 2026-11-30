"""14 small, pure Python functions, each specified by a plain-English behavior
description only (no code shown to the model). Each has a CORRECT reference
implementation and a BUGGY implementation with exactly one seeded defect.
Probe inputs let sanity_check.py confirm each bug is real before any model call.
"""

TASKS = [
    {
        "id": "clamp_range",
        "signature": "def clamp(value, lo, hi):",
        "description": "clamp(value, lo, hi) returns value restricted to the closed range [lo, hi]: "
                        "if value < lo return lo, if value > hi return hi, otherwise return value unchanged.",
        "correct_code": "def clamp(value, lo, hi):\n    if value < lo:\n        return lo\n    if value > hi:\n        return hi\n    return value\n",
        "buggy_code": "def clamp(value, lo, hi):\n    if value < lo:\n        return lo\n    if value > hi:\n        return hi - 1\n    return value\n",
        "probes": [(5, 0, 10), (12, 0, 10), (-3, 0, 10), (10, 0, 10)],
    },
    {
        "id": "is_palindrome_normalized",
        "signature": "def is_palindrome(s):",
        "description": "is_palindrome(s) returns True if the string reads the same forwards and backwards, "
                        "ignoring letter case and ignoring spaces (so 'Nurses Run' and 'A man a plan a canal Panama' are palindromes).",
        "correct_code": "def is_palindrome(s):\n    t = s.lower().replace(' ', '')\n    return t == t[::-1]\n",
        "buggy_code": "def is_palindrome(s):\n    t = s.replace(' ', '')\n    return t == t[::-1]\n",
        "probes": ["Nurses Run", "Hello", "Was it a car or a cat I saw"],
    },
    {
        "id": "dedupe_preserve_order",
        "signature": "def dedupe(items):",
        "description": "dedupe(items) returns a new list with duplicate elements removed, keeping only the "
                        "first occurrence of each value, and preserving the original relative order of the kept elements.",
        "correct_code": "def dedupe(items):\n    seen = set()\n    out = []\n    for x in items:\n        if x not in seen:\n            seen.add(x)\n            out.append(x)\n    return out\n",
        "buggy_code": "def dedupe(items):\n    return list(set(items))\n",
        "probes": [[3, 1, 2, 1, 3], [5, 4, 5, 4]],
    },
    {
        "id": "merge_sorted",
        "signature": "def merge_sorted(a, b):",
        "description": "merge_sorted(a, b) takes two already-sorted lists of numbers and returns one merged "
                        "sorted list containing every element from both (including duplicates), in ascending order.",
        "correct_code": "def merge_sorted(a, b):\n    i = j = 0\n    out = []\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            out.append(a[i]); i += 1\n        else:\n            out.append(b[j]); j += 1\n    out.extend(a[i:])\n    out.extend(b[j:])\n    return out\n",
        "buggy_code": "def merge_sorted(a, b):\n    i = j = 0\n    out = []\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            out.append(a[i]); i += 1\n        else:\n            out.append(b[j]); j += 1\n    out.extend(a[i:])\n    return out\n",
        "probes": [([1, 3, 5], [2, 4, 6]), ([1, 2], [10, 20, 30])],
    },
    {
        "id": "moving_average",
        "signature": "def moving_average(nums, window):",
        "description": "moving_average(nums, window) returns a list of averages of every contiguous "
                        "'window'-sized slice of nums, in order (so for nums=[1,2,3,4] and window=2, the result is [1.5, 2.5, 3.5]). "
                        "The output has exactly len(nums) - window + 1 elements.",
        "correct_code": "def moving_average(nums, window):\n    out = []\n    for i in range(len(nums) - window + 1):\n        out.append(sum(nums[i:i + window]) / window)\n    return out\n",
        "buggy_code": "def moving_average(nums, window):\n    out = []\n    for i in range(len(nums) - window):\n        out.append(sum(nums[i:i + window]) / window)\n    return out\n",
        "probes": [([1, 2, 3, 4], 2), ([5, 5, 5], 1)],
    },
    {
        "id": "safe_divide_zero",
        "signature": "def safe_divide(a, b):",
        "description": "safe_divide(a, b) returns a / b as a float. If b is 0, it raises a ZeroDivisionError "
                        "(it does not return None or any other sentinel value on division by zero).",
        "correct_code": "def safe_divide(a, b):\n    if b == 0:\n        raise ZeroDivisionError('division by zero')\n    return a / b\n",
        "buggy_code": "def safe_divide(a, b):\n    if b == 0:\n        return None\n    return a / b\n",
        "probes": [(10, 2), (5, 0)],
    },
    {
        "id": "flatten_fully",
        "signature": "def flatten(nested):",
        "description": "flatten(nested) takes a list that may contain other lists nested arbitrarily deep, "
                        "and returns a single flat list containing all the non-list leaf elements, in their original left-to-right order.",
        "correct_code": "def flatten(nested):\n    out = []\n    for x in nested:\n        if isinstance(x, list):\n            out.extend(flatten(x))\n        else:\n            out.append(x)\n    return out\n",
        "buggy_code": "def flatten(nested):\n    out = []\n    for x in nested:\n        if isinstance(x, list):\n            out.extend(x)\n        else:\n            out.append(x)\n    return out\n",
        "probes": [[1, [2, [3, 4], 5], 6], [[1, [2]], [3]]],
    },
    {
        "id": "binary_search",
        "signature": "def binary_search(arr, target):",
        "description": "binary_search(arr, target) takes a sorted list of numbers and returns the index of "
                        "target if it's present, or -1 if it is not present in arr.",
        "correct_code": "def binary_search(arr, target):\n    lo, hi = 0, len(arr) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if arr[mid] == target:\n            return mid\n        if arr[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1\n",
        "buggy_code": "def binary_search(arr, target):\n    lo, hi = 0, len(arr) - 1\n    while lo < hi:\n        mid = (lo + hi) // 2\n        if arr[mid] == target:\n            return mid\n        if arr[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1\n",
        "probes": [([1, 3, 5, 7, 9], 9), ([1, 3, 5, 7, 9], 1), ([2, 4, 6], 5)],
    },
    {
        "id": "rotate_list",
        "signature": "def rotate(items, k):",
        "description": "rotate(items, k) returns a new list with items rotated to the right by k positions "
                        "(the last k elements move to the front). k can be any non-negative integer, including values larger than len(items), "
                        "which should wrap around using k mod len(items).",
        "correct_code": "def rotate(items, k):\n    if not items:\n        return list(items)\n    n = len(items)\n    k = k % n\n    return items[-k:] + items[:-k] if k else list(items)\n",
        "buggy_code": "def rotate(items, k):\n    if not items:\n        return list(items)\n    n = len(items)\n    return items[-k:] + items[:-k] if k else list(items)\n",
        "probes": [([1, 2, 3, 4, 5], 2), ([1, 2, 3], 5)],
    },
    {
        "id": "count_vowels_case_insensitive",
        "signature": "def count_vowels(s):",
        "description": "count_vowels(s) returns the number of vowel characters (a, e, i, o, u) in the string, "
                        "counting both uppercase and lowercase vowels (y is never counted as a vowel).",
        "correct_code": "def count_vowels(s):\n    return sum(1 for c in s.lower() if c in 'aeiou')\n",
        "buggy_code": "def count_vowels(s):\n    return sum(1 for c in s if c in 'aeiou')\n",
        "probes": ["Hello World", "AEIOU", "Sky"],
    },
    {
        "id": "running_total",
        "signature": "def running_total(nums):",
        "description": "running_total(nums) returns a list of cumulative sums, the same length as nums, where "
                        "result[i] is the sum of nums[0..i] inclusive (so running_total([1,2,3]) == [1, 3, 6]).",
        "correct_code": "def running_total(nums):\n    out = []\n    total = 0\n    for n in nums:\n        total += n\n        out.append(total)\n    return out\n",
        "buggy_code": "def running_total(nums):\n    out = []\n    total = 0\n    for n in nums[1:]:\n        total += n\n        out.append(total)\n    return out\n",
        "probes": [[1, 2, 3], [5, 0, -2, 4]],
    },
    {
        "id": "chunk_list",
        "signature": "def chunk(items, size):",
        "description": "chunk(items, size) splits items into consecutive sublists of length 'size', except the "
                        "last sublist which may be shorter if len(items) is not evenly divisible by size. Every original element "
                        "appears in exactly one output sublist (nothing is dropped).",
        "correct_code": "def chunk(items, size):\n    return [items[i:i + size] for i in range(0, len(items), size)]\n",
        "buggy_code": "def chunk(items, size):\n    n = len(items) // size\n    return [items[i * size:(i + 1) * size] for i in range(n)]\n",
        "probes": [([1, 2, 3, 4, 5], 2), ([1, 2, 3], 5)],
    },
    {
        "id": "is_non_decreasing",
        "signature": "def is_sorted(items):",
        "description": "is_sorted(items) returns True if the list is sorted in non-decreasing order, meaning "
                        "each element is greater than or equal to the one before it (equal adjacent elements are allowed and still count as sorted).",
        "correct_code": "def is_sorted(items):\n    return all(items[i] <= items[i + 1] for i in range(len(items) - 1))\n",
        "buggy_code": "def is_sorted(items):\n    return all(items[i] < items[i + 1] for i in range(len(items) - 1))\n",
        "probes": [[1, 2, 2, 3], [1, 2, 3], [3, 2, 1]],
    },
    {
        "id": "title_case_all_words",
        "signature": "def title_case(s):",
        "description": "title_case(s) returns the string with the first letter of every word capitalized and the "
                        "rest of each word lowercased, where words are separated by single spaces (e.g. 'hello world' becomes 'Hello World', "
                        "and 'the CAT sat' becomes 'The Cat Sat').",
        "correct_code": "def title_case(s):\n    return ' '.join(w[:1].upper() + w[1:].lower() for w in s.split(' ') if w != '') \n",
        "buggy_code": "def title_case(s):\n    words = s.split(' ')\n    return words[0][:1].upper() + words[0][1:].lower() + ' ' + ' '.join(words[1:])\n",
        "probes": ["hello world", "the CAT sat", "a B c"],
    },
]
