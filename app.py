from flask import Flask , render_template
from config import Config
from database import init_app
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.student import student_bp
from routes.lecturer import lecturer_bp
from routes.cod import cod_bp
from routes.course import course_bp
from routes.registration import registration_bp
from routes.scheduling import scheduling_bp
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(lecturer_bp)
    app.register_blueprint(cod_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(registration_bp)
    app.register_blueprint(scheduling_bp)
    init_app(app)
    @app.route('/')
    def home():
        return render_template('index.html')
    return app
if __name__=='__main__':
    app = create_app()
    app.run(debug=True)