from textkit.text import is_palindrome, parse_kv, slugify, word_freq


def test_slugify_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_slugify_spaces_and_hyphens():
    assert slugify("  A  --  B ") == "a-b"


def test_word_freq():
    assert word_freq("The cat. the DOG, the end") == {"the": 3, "cat": 1, "dog": 1, "end": 1}


def test_parse_kv():
    assert parse_kv("a=1; b = 2;;") == {"a": "1", "b": "2"}


def test_parse_kv_empty():
    assert parse_kv("") == {}


def test_palindrome_true():
    assert is_palindrome("A man, a plan, a canal: Panama")


def test_palindrome_false():
    assert not is_palindrome("hello")
