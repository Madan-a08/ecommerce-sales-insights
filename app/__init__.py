from flask import Flask

from config import BASE_DIR


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=str(BASE_DIR / "static"),
        template_folder=str(BASE_DIR / "templates"),
    )
    app.config["JSON_SORT_KEYS"] = False

    from app import routes

    app.register_blueprint(routes.bp)
    return app
