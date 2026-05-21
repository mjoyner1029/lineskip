import os
from flask import Flask
from src.config import config_by_name
from src.extensions import db, migrate, jwt, cors, socketio


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)
    socketio.init_app(app)

    # Import all models so Migrate sees them
    from src import models  # noqa: F401

    # Register blueprints
    from src.routes.auth import auth_bp
    from src.routes.jobs import jobs_bp
    from src.routes.tracking import tracking_bp
    from src.routes.payments import payments_bp
    from src.routes.ratings import ratings_bp
    from src.routes.users import users_bp
    from src.routes.worker import worker_bp
    from src.routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(jobs_bp, url_prefix="/api/jobs")
    app.register_blueprint(tracking_bp, url_prefix="/api/jobs")
    app.register_blueprint(payments_bp, url_prefix="/api/payments")
    app.register_blueprint(ratings_bp, url_prefix="/api/jobs")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(worker_bp, url_prefix="/api/worker")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")

    # Register socket events
    from src.sockets import events  # noqa: F401

    @app.route("/")
    def index():
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>LineSkip API</title>
            <style>
                body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
                       max-width: 800px; margin: 50px auto; padding: 20px; }
                h1 { color: #2563eb; }
                .endpoint { background: #f3f4f6; padding: 15px; margin: 10px 0; border-radius: 8px; }
                .method { display: inline-block; padding: 4px 8px; border-radius: 4px; font-weight: bold; 
                         color: white; font-size: 12px; margin-right: 10px; }
                .get { background: #10b981; }
                .post { background: #3b82f6; }
                code { background: #e5e7eb; padding: 2px 6px; border-radius: 4px; font-size: 14px; }
            </style>
        </head>
        <body>
            <h1>🚀 LineSkip API Server</h1>
            <p>Server is running successfully on port 5000</p>
            
            <h2>Available Endpoints</h2>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/health</code>
                <p>Health check endpoint</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/auth/register</code>
                <p>Register a new user (customer or worker)</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/auth/login</code>
                <p>Login and receive JWT token</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/auth/me</code>
                <p>Get current user profile (requires authentication)</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/api/jobs</code>
                <p>Create a new job request (requires authentication)</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/jobs/nearby?lat=X&lng=Y</code>
                <p>Get nearby available jobs (requires authentication)</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/api/jobs/:id</code>
                <p>Get job details by ID (requires authentication)</p>
            </div>
            
            <h3>Quick Test</h3>
            <p>Try: <code>curl http://localhost:5000/api/health</code></p>
        </body>
        </html>
        """

    @app.route("/api/health")
    def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    app = create_app()
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)
