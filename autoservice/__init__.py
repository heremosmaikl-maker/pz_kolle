from pathlib import Path

import click
from flask import Flask

from . import core, storage
from .auth import set_password
from .web import bp
from .error_handlers import register_error_handlers

def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config.from_mapping(DATABASE=str(Path(app.instance_path) / 'autoservice.sqlite3'),
                            SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
                            MAX_CONTENT_LENGTH=64 * 1024)
    if config:
        app.config.update(config)
    configure_release(app)
    if not app.config.get('SECRET_KEY'):
        app.config['SECRET_KEY'] = core.load_secret(app.instance_path)
    app.teardown_appcontext(storage.close)
    app.before_request(core.check_csrf)
    app.jinja_env.globals['csrf_token'] = core.csrf_token
    app.register_blueprint(bp)
    register_error_handlers(app)
    with app.app_context():
        storage.initialize()

    @app.cli.command('init-admin')
    @click.password_option()
    def init_admin(password):
        try:
            set_password(password)
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo('Administrator password saved.')

    return app


# Practical work 5: extension contract
def configure_release(app):
    """Set application version metadata; return None."""
    app.config.setdefault('APP_VERSION', '1.0.0')
