import os
from flask import g
from .db import init_db

def init_app(app):

    os.makedirs(
        os.path.dirname(app.config['DATABASE']),
        exist_ok=True
    )
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

def close_db(e=None):

    db = g.pop('db', None)

    if db is not None:
        db.close()