from flask import Flask
from autoservice import configure_release, create_app


def test_configure_release_default():
    app = Flask(__name__)
    assert configure_release(app) is None
    assert app.config['APP_VERSION'] == '1.0.0'


def test_configure_release_preserves_override(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                      'DATABASE': str(tmp_path / 'test.sqlite3'),
                      'APP_VERSION': 'custom-test'})
    assert app.config['APP_VERSION'] == 'custom-test'
    assert 'custom-test' in app.test_client().get('/').get_data(as_text=True)
