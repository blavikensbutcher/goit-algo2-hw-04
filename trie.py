class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.value = None


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self._size = 0

    def put(self, key, value):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")

        current = self.root
        for char in key:
            if char not in current.children:
                current.children[char] = TrieNode()
            current = current.children[char]

        if not current.is_end_of_word:
            self._size += 1

        current.value = value
        current.is_end_of_word = True

    def get(self, key):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")

        current = self.root
        for char in key:
            if char not in current.children:
                return None
            current = current.children[char]

        return current.value if current.is_end_of_word else None

    def __len__(self):
        return self._size

    def _find_node(self, prefix):
        current = self.root
        for char in prefix:
            if char not in current.children:
                return None
            current = current.children[char]
        return current
