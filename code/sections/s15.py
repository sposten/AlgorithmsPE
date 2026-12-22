"""Section 15: Tries: Trees Made of Letters (listings from the guide)."""
class TrieNode:
    __slots__ = ("kids", "word")
    def __init__(self):
        self.kids, self.word = {}, False

class Trie:
    def __init__(self, words=()):
        self.root, self.nodes = TrieNode(), 1
        for w in words:
            self.add(w)

    def add(self, word):
        node = self.root
        for ch in word:
            if ch not in node.kids:
                node.kids[ch] = TrieNode()
                self.nodes += 1
            node = node.kids[ch]
        node.word = True

    def starting_with(self, prefix):
        node = self.root
        for ch in prefix:
            node = node.kids.get(ch)
            if node is None:
                return []
        out, stack = [], [(node, prefix)]
        while stack:
            node, text = stack.pop()
            if node.word:
                out.append(text)
            for ch in sorted(node.kids, reverse=True):
                stack.append((node.kids[ch], text + ch))
        return out

t = Trie(["car", "card", "care", "cat", "dog", "do"])
print(t.starting_with("car"), t.starting_with("do"), t.starting_with("x"), t.nodes)
