import sqlite3

from flask import current_app, Blueprint, abort, flash, redirect, render_template, request, session, url_for

from .auth import admin_required, authenticate
from .catalog import list_services
from .orders import STATUSES, create_order, get_public_status, list_orders, update_status
from .stats import dashboard_totals, summary
from .storage import database_health

bp = Blueprint('web', __name__)


@bp.get('/')
def home():
    return render_template('home.html', services=list_services())


@bp.post('/orders')
def submit():
    try:
        code = create_order(request.form)
    except ValueError as exc:
        return render_template('home.html', services=list_services(), error=str(exc), values=request.form), 400
    return redirect(url_for('web.confirmation', code=code), code=303)


@bp.get('/confirmation/<code>')
def confirmation(code):
    order = get_public_status(code)
    if order is None:
        abort(404)
    return render_template('status.html', order=order, code=code, created=True)


@bp.route('/status', methods=['GET', 'POST'])
def status():
    code = request.form.get('code', '').strip() if request.method == 'POST' else ''
    order = get_public_status(code) if code else None
    return render_template('status.html', code=code, order=order, created=False)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if authenticate(request.form.get('password', '')):
            session.clear()
            session['admin'] = True
            return redirect(url_for('web.admin'), code=303)
        flash('Неверный пароль.')
    return render_template('login.html')


@bp.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('web.home'), code=303)


@bp.get('/admin')
@admin_required
def admin():
    query = request.args.get('q', '')
    state = request.args.get('status', '')
    return render_template('admin.html', orders=list_orders(query, state), counts=summary(), statuses=STATUSES, query=query, state=state)


@bp.post('/admin/orders/<int:order_id>')
@admin_required
def change_status(order_id):
    try:
        if not update_status(order_id, request.form.get('status', '')):
            abort(404)
    except ValueError as exc:
        abort(400, str(exc))
    return redirect(url_for('web.admin'), code=303)


@bp.get('/health')
def health():
    if not database_health():
        return {'status': 'unavailable'}, 503
    return {'status': 'ok'}


# Practical work 5: extension contract
def diagnostics_payload():
    """Return a diagnostic dict without private customer data."""
    healthy = database_health()
    return {'database': healthy,
            'totals': dashboard_totals() if healthy else None,
            'version': current_app.config['APP_VERSION']}


@bp.get('/admin/diagnostics')
@admin_required
def diagnostics():
    try:
        payload = diagnostics_payload()
    except sqlite3.Error:
        payload = {'database': False, 'totals': None,
                   'version': current_app.config['APP_VERSION']}
    return payload, 200 if payload['database'] else 503
