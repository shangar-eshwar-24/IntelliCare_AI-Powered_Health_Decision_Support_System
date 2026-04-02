"""Flask app entry point for AI Health Decision Support System."""
import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from routes.symptom import symptom_bp
from routes.risk import risk_bp
from routes.prescription import prescription_bp
from routes.report import report_bp

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend')


def create_app():
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB upload limit

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    app.register_blueprint(symptom_bp)
    app.register_blueprint(risk_bp)
    app.register_blueprint(prescription_bp)
    app.register_blueprint(report_bp)

    @app.route('/')
    def health():
        return {"status": "ok", "message": "AI Health Decision Support System API running"}

    # Serve frontend at /app
    @app.route('/app')
    @app.route('/app/')
    def frontend_index():
        return send_from_directory(FRONTEND_DIR, 'index.html')

    @app.route('/app/<path:filename>')
    def frontend_files(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    @app.errorhandler(400)
    def bad_request(e):
        return {"error": "Bad request", "message": str(e)}, 400

    @app.errorhandler(404)
    def not_found(e):
        return {"error": "Not found", "message": str(e)}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {"error": "Internal server error", "message": str(e)}, 500

    @app.errorhandler(413)
    def file_too_large(e):
        return {"error": "File too large", "message": "Maximum file size is 16 MB"}, 413

    return app


if __name__ == '__main__':
    app = create_app()
    print("Starting AI Health Decision Support System...")
    print("API available at: http://localhost:5000")
    print("Frontend  UI at:  http://localhost:5000/app")
    app.run(debug=True, host='0.0.0.0', port=5000)
