from typing import Optional, Type

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect

from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()
csrf = CSRFProtect()


def create_app(config_class: Optional[Type[Config]] = None) -> Flask:
    """Application factory for the SNARE sneakers catalog."""
    app = Flask(__name__)
    app.config.from_object(config_class or Config)

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "routes.login"
    login_manager.login_message_category = "info"

    from .models import User  # noqa: WPS433

    @login_manager.user_loader
    def load_user(user_id: str) -> Optional["User"]:
        if user_id and user_id.isdigit():
            return User.query.get(int(user_id))
        return None

    from .routes import bp as routes_bp  # noqa: WPS433

    app.register_blueprint(routes_bp)

    with app.app_context():
        # Cria as tabelas se não existirem (não recria automaticamente)
        db.create_all()

    return app
