import re
import secrets

from .catalog import service_exists
from .core import valid_lookup_code
from .storage import connection, execute_transaction
from .exceptions import ValidationError

STATUSES = ('Новая', 'В работе', 'Выполнена', 'Отменена')


def create_order(data):
    fields = {k: data.get(k, '').strip() for k in ('customer', 'phone', 'car', 'service', 'description')}
    limits = {'customer': 100, 'phone': 30, 'car': 120, 'service': 100, 'description': 1000}
    if any(not value or len(value) > limits[key] for key, value in fields.items()):
        raise ValidationError('Заполните все поля и проверьте длину текста.')
    phone = fields['phone']
    if not re.fullmatch(r'[+0-9() .-]+', phone) or not 7 <= len(re.sub(r'\D', '', phone)) <= 15:
        raise ValidationError('Укажите корректный телефон.')
    if not service_exists(fields['service']):
        raise ValidationError('Выберите услугу из списка.')
    code = secrets.token_urlsafe(18)
    def operation(db):
        db.execute(
            'INSERT INTO orders '
            '(code, customer, phone, car, service, description) '
            'VALUES (?, ?, ?, ?, ?, ?)',
            (
                code,
                fields['customer'],
                fields['phone'],
                fields['car'],
                fields['service'],
                fields['description'],
            ),
        )
        return code

    return execute_transaction(operation)


def find_order(code):
    return connection().execute('SELECT service, status, created_at FROM orders WHERE code=?', (code,)).fetchone()


def list_orders(query='', status=''):
    term = '%' + query.strip()[:120] + '%'
    return connection().execute('''SELECT * FROM orders
        WHERE (customer LIKE ? OR car LIKE ? OR phone LIKE ?)
        AND (? = '' OR status = ?) ORDER BY id DESC''', (term, term, term, status, status)).fetchall()


def update_status(order_id, status):
    if status not in STATUSES:
        raise ValidationError('Недопустимый статус.')

    def operation(db):
        cur = db.execute(
            'UPDATE orders SET status=? WHERE id=?',
            (status, order_id),
        )
        return cur.rowcount == 1

    return execute_transaction(operation)


# Practical work 5: extension contract
def get_public_status(code):
    """Return public status dict or None for an unknown code."""
    if not valid_lookup_code(code):
        return None
    row = find_order(code)
    if row is None:
        return None
    return {key: row[key] for key in ('service', 'status', 'created_at')}
