try:
    import pytest
    pytest.register_assert_rewrite('tests.testlib')
except ImportError:
    pass
