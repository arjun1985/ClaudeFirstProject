"""Game routes"""
import json
from datetime import datetime
from flask import render_template, redirect, url_for, flash, session, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.game import game_bp
from app.game.game_logic import CountingGame
from app.models import Child, Progress, GameSession


@game_bp.route('/select-child')
@login_required
def select_child():
    """Child selection screen"""
    children = current_user.children.order_by(Child.last_played.desc()).all()

    if not children:
        flash('Please add a child profile first', 'info')
        return redirect(url_for('parent.add_child'))

    return render_template('game/select_child.html', children=children)


@game_bp.route('/start/<int:child_id>')
@login_required
def start_game(child_id):
    """Start game for selected child"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('game.select_child'))

    # Update last played
    child.last_played = datetime.utcnow()

    # Create new game session
    game_session = GameSession(child_id=child.id)
    db.session.add(game_session)
    db.session.commit()

    # Store session info
    session['active_child_id'] = child.id
    session['game_session_id'] = game_session.id
    session['current_activity_index'] = 0

    return redirect(url_for('game.menu'))


@game_bp.route('/menu')
@login_required
def menu():
    """Game menu - choose activity type or continue learning"""
    child_id = session.get('active_child_id')
    if not child_id:
        return redirect(url_for('game.select_child'))

    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('game.select_child'))

    return render_template('game/menu.html', child=child)


@game_bp.route('/play')
@login_required
def play():
    """Main game play interface"""
    child_id = session.get('active_child_id')
    if not child_id:
        return redirect(url_for('game.select_child'))

    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('game.select_child'))

    # Get mastered numbers
    mastered_progress = Progress.query.filter_by(child_id=child.id, mastered=True).all()
    mastered_numbers = [p.number for p in mastered_progress]

    # Initialize game engine
    game = CountingGame(child_level=child.current_level)
    next_number = game.get_next_number(mastered_numbers)

    # Generate activity set
    activities = game.generate_activity_set(next_number)

    # Store in session
    session['current_number'] = next_number
    session['activities'] = activities
    session['current_activity_index'] = 0
    session['activity_attempts'] = {}

    return render_template('game/play.html', child=child, activity=activities[0], number=next_number)


@game_bp.route('/next-activity', methods=['POST'])
@login_required
def next_activity():
    """Move to next activity in the set"""
    child_id = session.get('active_child_id')
    if not child_id:
        return jsonify({'error': 'No active session'}), 400

    activities = session.get('activities', [])
    current_index = session.get('current_activity_index', 0)

    # Move to next activity
    next_index = current_index + 1

    if next_index >= len(activities):
        # All activities completed for this number
        return jsonify({
            'completed': True,
            'redirect': url_for('game.number_completed')
        })

    session['current_activity_index'] = next_index

    return jsonify({
        'completed': False,
        'activity': activities[next_index]
    })


@game_bp.route('/check-answer', methods=['POST'])
@login_required
def check_answer():
    """Check user's answer"""
    data = request.get_json()
    user_answer = data.get('answer')
    activity_type = data.get('activity_type')

    child_id = session.get('active_child_id')
    if not child_id:
        return jsonify({'error': 'No active session'}), 400

    activities = session.get('activities', [])
    current_index = session.get('current_activity_index', 0)
    current_activity = activities[current_index]

    # Initialize game engine
    game = CountingGame()

    # Track attempts for this activity
    activity_key = f"{current_activity['activity_type']}_{current_index}"
    attempts = session.get('activity_attempts', {})
    attempts[activity_key] = attempts.get(activity_key, 0) + 1
    session['activity_attempts'] = attempts

    # Check answer
    is_correct, feedback = game.check_answer(current_activity, user_answer)

    return jsonify({
        'correct': is_correct,
        'feedback': feedback,
        'attempts': attempts[activity_key]
    })


@game_bp.route('/number-completed')
@login_required
def number_completed():
    """Number completion celebration"""
    child_id = session.get('active_child_id')
    current_number = session.get('current_number')
    activity_attempts = session.get('activity_attempts', {})

    if not child_id or not current_number:
        return redirect(url_for('game.menu'))

    child = Child.query.get_or_404(child_id)

    # Calculate stars earned
    game = CountingGame()
    total_attempts = sum(activity_attempts.values())
    correct_on_first_try = all(attempts == 1 for attempts in activity_attempts.values())
    stars = game.calculate_stars(len(activity_attempts), correct_on_first_try)

    # Update progress
    progress = Progress.query.filter_by(child_id=child.id, number=current_number).first()
    if not progress:
        progress = Progress(child_id=child.id, number=current_number)
        db.session.add(progress)

    progress.attempts += len(activity_attempts)
    progress.correct_attempts += len(activity_attempts)  # All must be correct to complete
    progress.stars_earned = max(progress.stars_earned, stars)
    progress.last_practiced = datetime.utcnow()
    progress.update_mastery()

    # Update child stats
    child.total_stars += stars
    if current_number >= child.current_level:
        child.current_level = current_number + 1

    # Update game session
    game_session_id = session.get('game_session_id')
    if game_session_id:
        game_session = GameSession.query.get(game_session_id)
        if game_session:
            numbers_completed = json.loads(game_session.numbers_completed)
            numbers_completed.append(current_number)
            game_session.numbers_completed = json.dumps(numbers_completed)
            game_session.stars_earned += stars
            game_session.total_attempts += len(activity_attempts)
            game_session.correct_attempts += len(activity_attempts)

    db.session.commit()

    # Check for milestone celebration
    show_celebration = game.should_show_celebration(current_number)

    return render_template('game/number_completed.html',
                           child=child,
                           number=current_number,
                           stars=stars,
                           show_celebration=show_celebration)


@game_bp.route('/end-session')
@login_required
def end_session():
    """End current game session"""
    game_session_id = session.get('game_session_id')
    child_id = session.get('active_child_id')

    if game_session_id:
        game_session = GameSession.query.get(game_session_id)
        if game_session:
            game_session.ended_at = datetime.utcnow()
            game_session.duration_seconds = int((game_session.ended_at - game_session.started_at).total_seconds())
            db.session.commit()

    # Clear session
    session.pop('active_child_id', None)
    session.pop('game_session_id', None)
    session.pop('current_number', None)
    session.pop('activities', None)
    session.pop('current_activity_index', None)
    session.pop('activity_attempts', None)

    if child_id:
        return redirect(url_for('parent.view_child', child_id=child_id))

    return redirect(url_for('parent.dashboard'))
