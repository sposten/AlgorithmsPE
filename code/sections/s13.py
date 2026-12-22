"""Section 13: Binary Search Trees, and One That Balances Itself (listings from the guide)."""
class T:
    __slots__ = ("key", "left", "right", "h")
    def __init__(self, key):
        self.key, self.left, self.right, self.h = key, None, None, 1

def height(t):
    return t.h if t else 0

def fix_height(t):
    t.h = 1 + max(height(t.left), height(t.right))

def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    fix_height(y)                         # y is lower now, so fix it first
    fix_height(x)
    return x

def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    fix_height(x)
    fix_height(y)
    return y

def rebalance(t):
    fix_height(t)
    lean = height(t.left) - height(t.right)
    if lean > 1:                          # left side too tall
        if height(t.left.left) < height(t.left.right):
            t.left = rotate_left(t.left)  # straighten a zigzag first
        return rotate_right(t)
    if lean < -1:
        if height(t.right.right) < height(t.right.left):
            t.right = rotate_right(t.right)
        return rotate_left(t)
    return t

def insert(t, key):
    if t is None:
        return T(key)
    if key < t.key:
        t.left = insert(t.left, key)
    elif key > t.key:
        t.right = insert(t.right, key)
    return rebalance(t)                   # repair on the way back up

def delete(t, key):
    if t is None:
        return None
    if key < t.key:
        t.left = delete(t.left, key)
    elif key > t.key:
        t.right = delete(t.right, key)
    elif t.left is None or t.right is None:
        return t.left or t.right          # zero or one child: splice it out
    else:
        after = t.right                   # two children: borrow the next key up
        while after.left:
            after = after.left
        t.key = after.key
        t.right = delete(t.right, after.key)
    return rebalance(t)

def in_order(t):
    return in_order(t.left) + [t.key] + in_order(t.right) if t else []

root = None
for k in range(1, 1001):                  # worst-case order for a plain BST
    root = insert(root, k)
print("height", root.h, "sorted", in_order(root) == list(range(1, 1001)))
for k in range(1, 1001, 2):
    root = delete(root, k)
print("height", root.h, "keys", len(in_order(root)))
