from trie import Trie


class Homework(Trie):
    def _validate_string(self, value, name):
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")

    def count_words_with_suffix(self, pattern) -> int:
        self._validate_string(pattern, "pattern")

        def dfs(node, current_word):
            count = 0
            if node.is_end_of_word and current_word.endswith(pattern):
                count += 1
            for char, child in node.children.items():
                count += dfs(child, current_word + char)
            return count

        return dfs(self.root, "")

    def has_prefix(self, prefix) -> bool:
        self._validate_string(prefix, "prefix")

        if prefix == "":
            return len(self) > 0

        return self._find_node(prefix) is not None


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") is True  # apple, application
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True  # banana
    assert trie.has_prefix("ca") is True  # cat

    # Додаткові перевірки
    assert trie.count_words_with_suffix("xyz") == 0
    assert trie.count_words_with_suffix("") == 4
    assert trie.has_prefix("cat") is True
    assert trie.has_prefix("application") is True

    try:
        trie.has_prefix(123)
    except TypeError:
        pass
    else:
        raise AssertionError("Expected TypeError for non-string prefix")

    try:
        trie.count_words_with_suffix(None)
    except TypeError:
        pass
    else:
        raise AssertionError("Expected TypeError for non-string pattern")

    print("All tests passed!")
