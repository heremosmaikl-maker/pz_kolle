import pytest
from autoservice import create_app
from autoservice.auth import set_password


@pytest.fixture
def app(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only', 'DATABASE': str(tmp_path / 'test.sqlite3')})
    with app.app_context():
        set_password('test-password-123')
    return app


def token(client):
    with client.session_transaction() as session:
        session['csrf'] = 'test-token'
    return 'test-token'


def submit(client, **changes):
    data = dict(customer='Учебный клиент', phone='+79000000000', car='Toyota Camry', service='Диагностика', description='Проверка двигателя', csrf=token(client))
    data.update(changes)
    return client.post('/orders', data=data)


def test_home(app):
    assert app.test_client().get('/').status_code == 200


def test_health(app):
    assert app.test_client().get('/health').json == {'status': 'ok'}


def test_create_order(app):
    client = app.test_client()
    r = submit(client)
    assert r.status_code == 303
    assert 'Новая' in client.get(r.location).get_data(as_text=True)


def test_bad_phone(app):
    assert submit(app.test_client(), phone='abc').status_code == 400


def test_csrf(app):
    assert app.test_client().post('/orders', data={}).status_code == 400


def test_admin_protected(app):
    assert app.test_client().get('/admin').status_code == 302


def test_full_workflow(app):
    client = app.test_client()
    r = submit(client)
    assert client.post('/login', data={'password': 'test-password-123', 'csrf': token(client)}).status_code == 303
    assert 'Toyota Camry' in client.get('/admin').get_data(as_text=True)
    assert client.post('/admin/orders/1', data={'status': 'В работе', 'csrf': token(client)}).status_code == 303
    assert 'В работе' in client.get(r.location).get_data(as_text=True)
    assert client.post('/admin/orders/1', data={'status': 'invalid', 'csrf': token(client)}).status_code == 400
    assert client.post('/logout', data={'csrf': token(client)}).status_code == 303
    assert client.get('/admin').status_code == 302
