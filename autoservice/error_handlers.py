import sqlite3

from flask import jsonify
from werkzeug.exceptions import HTTPException

from .exceptions import (
    AutoServiceError,
    ValidationError,
    OrderNotFoundError,
    DatabaseError,
    AuthenticationError,
)


def register_error_handlers(app):

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        app.logger.warning("Validation error")
        return jsonify(error=str(error)), 400

    @app.errorhandler(OrderNotFoundError)
    def handle_order_not_found(error):
        app.logger.warning("Order not found")
        return jsonify(error="Заявка не найдена"), 404

    @app.errorhandler(AuthenticationError)
    def handle_authentication_error(error):
        app.logger.warning("Authentication error")
        return jsonify(error="Доступ запрещён"), 403

    @app.errorhandler(DatabaseError)
    @app.errorhandler(sqlite3.Error)
    def handle_database_error(error):
        app.logger.error("Database operation failed")
        return jsonify(error="База данных недоступна"), 503

    @app.errorhandler(AutoServiceError)
    def handle_application_error(error):
        app.logger.error("Application error")
        return jsonify(error="Ошибка приложения"), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return error

        app.logger.error(
            "Unexpected application error: %s",
            type(error).__name__,
        )
        return jsonify(error="Внутренняя ошибка сервера"), 500