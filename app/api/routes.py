"""API routes for AJAX requests"""
from flask import jsonify, request
from flask_login import login_required, current_user
from app.api import api_bp
from app.models import Child, Progress, GameSession


@api_bp.route('/child/<int:child_id>/progress')
@login_required
def get_child_progress(child_id):
    """Get child's progress data (API endpoint)"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    progress_data = Progress.query.filter_by(child_id=child_id).all()

    return jsonify({
        'child_id': child.id,
        'child_name': child.name,
        'current_level': child.current_level,
        'total_stars': child.total_stars,
        'completion_percentage': child.get_completion_percentage(),
        'mastered_count': child.get_mastered_count(),
        'progress': [{
            'number': p.number,
            'mastered': p.mastered,
            'stars': p.stars_earned,
            'attempts': p.attempts,
            'accuracy': p.get_accuracy()
        } for p in progress_data]
    })


@api_bp.route('/child/<int:child_id>/sessions')
@login_required
def get_child_sessions(child_id):
    """Get child's game sessions (API endpoint)"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    sessions = GameSession.query.filter_by(child_id=child_id)\
        .order_by(GameSession.started_at.desc())\
        .limit(20)\
        .all()

    return jsonify({
        'sessions': [{
            'id': s.id,
            'started_at': s.started_at.isoformat(),
            'ended_at': s.ended_at.isoformat() if s.ended_at else None,
            'duration_minutes': s.get_duration_minutes(),
            'stars_earned': s.stars_earned,
            'accuracy': s.get_accuracy(),
            'numbers_completed': s.numbers_completed
        } for s in sessions]
    })


@api_bp.route('/stats/overview')
@login_required
def get_stats_overview():
    """Get overview statistics for all children"""
    children = current_user.children.all()

    stats = []
    for child in children:
        stats.append({
            'child_id': child.id,
            'name': child.name,
            'age': child.age,
            'current_level': child.current_level,
            'completion_percentage': child.get_completion_percentage(),
            'total_stars': child.total_stars,
            'last_played': child.last_played.isoformat() if child.last_played else None
        })

    return jsonify({'children': stats})
