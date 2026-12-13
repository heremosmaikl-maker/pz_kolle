from autoservice import create_app
from autoservice.auth import set_password
from autoservice.core import valid_lookup_code
from autoservice.orders import create_order


def test_core_auth_integration(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                      'DATABASE': str(tmp_path / 'integration.sqlite3')})
    with app.app_context():
        set_password('test-password-123')
        code = create_order(dict(customer='Test customer', phone='+79000000000',
                                 car='Test car', service='Диагностика', description='Test only'))
    assert valid_lookup_code(code) is True
    client = app.test_client()
    assert client.get('/admin').status_code == 302
    with client.session_transaction() as session:
        session['admin'] = 'true'
        session['csrf'] = 'test-token'
    assert client.get('/admin').status_code == 302
    assert client.post('/login', data={'password': 'test-password-123',
                                      'csrf': 'test-token'}).status_code == 303
    assert client.get('/admin').status_code == 200
    with client.session_transaction() as session:
        session['csrf'] = 'test-token'
    assert client.post('/logout', data={'csrf': 'test-token'}).status_code == 303
    assert client.get('/admin').status_code == 302
