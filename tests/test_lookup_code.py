from autoservice.core import valid_lookup_code


def test_valid_lookup_code():
    assert valid_lookup_code('aB09_-' * 4) is True
    assert valid_lookup_code('a' * 24) is True


def test_invalid_lookup_code():
    for code in (None, 42, b'a' * 24, [], '', 'a' * 23, 'a' * 25,
                 'a' * 23 + '\n', 'a' * 23 + '/', 'a' * 23 + 'é'):
        assert valid_lookup_code(code) is False
