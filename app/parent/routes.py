"""Parent dashboard routes"""
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.parent import parent_bp
from app.parent.forms import AddChildForm, EditChildForm
from app.models import Child, Progress, GameSession


@parent_bp.route('/dashboard')
@login_required
def dashboard():
    """Parent dashboard showing all children"""
    children = current_user.children.order_by(Child.created_at.desc()).all()
    return render_template('parent/dashboard.html', children=children)


@parent_bp.route('/add-child', methods=['GET', 'POST'])
@login_required
def add_child():
    """Add a new child profile"""
    from config import Config

    # Check if parent has reached maximum children limit
    if current_user.children.count() >= Config.MAX_CHILDREN_PER_PARENT:
        flash(f'You have reached the maximum of {Config.MAX_CHILDREN_PER_PARENT} children per account.', 'warning')
        return redirect(url_for('parent.dashboard'))

    form = AddChildForm()
    if form.validate_on_submit():
        child = Child(
            parent_id=current_user.id,
            name=form.name.data,
            age=form.age.data,
            avatar_choice=form.avatar_choice.data
        )
        db.session.add(child)
        db.session.commit()

        flash(f'{child.name}\'s profile has been created!', 'success')
        return redirect(url_for('parent.dashboard'))

    return render_template('parent/add_child.html', form=form)


@parent_bp.route('/child/<int:child_id>')
@login_required
def view_child(child_id):
    """View child's progress and details"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('parent.dashboard'))

    # Get progress data
    progress_data = Progress.query.filter_by(child_id=child_id).order_by(Progress.number).all()

    # Get recent game sessions
    recent_sessions = GameSession.query.filter_by(child_id=child_id)\
        .order_by(GameSession.started_at.desc())\
        .limit(10)\
        .all()

    # Calculate statistics
    total_mastered = len([p for p in progress_data if p.mastered])
    total_stars = child.total_stars
    completion_percentage = child.get_completion_percentage()

    # Create progress grid (numbers 1-100)
    progress_grid = []
    for i in range(1, 101):
        prog = next((p for p in progress_data if p.number == i), None)
        progress_grid.append({
            'number': i,
            'mastered': prog.mastered if prog else False,
            'stars': prog.stars_earned if prog else 0,
            'attempted': prog is not None
        })

    return render_template('parent/view_child.html',
                           child=child,
                           progress_grid=progress_grid,
                           recent_sessions=recent_sessions,
                           total_mastered=total_mastered,
                           total_stars=total_stars,
                           completion_percentage=completion_percentage)


@parent_bp.route('/child/<int:child_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_child(child_id):
    """Edit child profile"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('parent.dashboard'))

    form = EditChildForm(obj=child)
    if form.validate_on_submit():
        child.name = form.name.data
        child.age = form.age.data
        child.avatar_choice = form.avatar_choice.data
        db.session.commit()

        flash(f'{child.name}\'s profile has been updated!', 'success')
        return redirect(url_for('parent.view_child', child_id=child.id))

    return render_template('parent/edit_child.html', form=form, child=child)


@parent_bp.route('/child/<int:child_id>/delete', methods=['POST'])
@login_required
def delete_child(child_id):
    """Delete child profile"""
    child = Child.query.get_or_404(child_id)

    # Ensure parent owns this child
    if child.parent_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('parent.dashboard'))

    child_name = child.name
    db.session.delete(child)
    db.session.commit()

    flash(f'{child_name}\'s profile has been deleted', 'info')
    return redirect(url_for('parent.dashboard'))


@parent_bp.route('/profile')
@login_required
def profile():
    """View parent profile"""
    children_count = current_user.children.count()
    return render_template('parent/profile.html', children_count=children_count)
