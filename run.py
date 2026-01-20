"""Application entry point"""
import os
from app import create_app, db
from app.models import Parent, Child, Progress, GameSession

# Create Flask application instance
app = create_app(os.getenv('FLASK_ENV') or 'development')


@app.shell_context_processor
def make_shell_context():
    """Make database models available in Flask shell"""
    return {
        'db': db,
        'Parent': Parent,
        'Child': Child,
        'Progress': Progress,
        'GameSession': GameSession
    }


if __name__ == '__main__':
    app.run(debug=True)
