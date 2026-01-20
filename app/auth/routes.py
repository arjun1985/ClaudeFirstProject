"""Authentication routes"""
import json
from datetime import datetime
from urllib.parse import urlparse
from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, current_user
from authlib.integrations.flask_client import OAuth
from app import db
from app.auth import auth_bp
from app.auth.forms import LoginForm, RegistrationForm, ForgotPasswordForm
from app.models import Parent

# Initialize OAuth
oauth = OAuth()


def init_oauth(app):
    """Initialize OAuth with app context"""
    oauth.init_app(app)
    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url=app.config['GOOGLE_DISCOVERY_URL'],
        client_kwargs={'scope': 'openid email profile'}
    )


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login with email and password"""
    if current_user.is_authenticated:
        return redirect(url_for('parent.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        parent = Parent.query.filter_by(email=form.email.data.lower()).first()

        if parent is None or not parent.check_password(form.password.data):
            flash('Invalid email or password', 'error')
            return redirect(url_for('auth.login'))

        # Check if this is an OAuth-only account
        if parent.oauth_provider and not parent.password_hash:
            flash(f'This account uses {parent.oauth_provider.title()} login. Please use the "Login with {parent.oauth_provider.title()}" button.', 'warning')
            return redirect(url_for('auth.login'))

        # Update last login
        parent.last_login = datetime.utcnow()
        db.session.commit()

        login_user(parent, remember=form.remember_me.data)
        flash(f'Welcome back, {parent.name}!', 'success')

        # Redirect to next page or dashboard
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('parent.dashboard')
        return redirect(next_page)

    return render_template('auth/login.html', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register new parent account"""
    if current_user.is_authenticated:
        return redirect(url_for('parent.dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        parent = Parent(
            email=form.email.data.lower(),
            name=form.name.data,
            oauth_provider='email'
        )
        parent.set_password(form.password.data)

        db.session.add(parent)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)


@auth_bp.route('/google-login')
def google_login():
    """Initiate Google OAuth login"""
    redirect_uri = url_for('auth.google_callback', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route('/google-callback')
def google_callback():
    """Handle Google OAuth callback"""
    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get('userinfo')

        if not user_info:
            flash('Failed to get user information from Google', 'error')
            return redirect(url_for('auth.login'))

        email = user_info.get('email')
        name = user_info.get('name')
        google_id = user_info.get('sub')
        picture = user_info.get('picture')

        if not email:
            flash('Email not provided by Google', 'error')
            return redirect(url_for('auth.login'))

        # Check if parent exists
        parent = Parent.query.filter_by(email=email.lower()).first()

        if parent:
            # Update OAuth information if needed
            if not parent.oauth_id or parent.oauth_provider != 'google':
                parent.oauth_provider = 'google'
                parent.oauth_id = google_id
                parent.profile_picture = picture

            # Update last login
            parent.last_login = datetime.utcnow()
            db.session.commit()

            login_user(parent, remember=True)
            flash(f'Welcome back, {parent.name}!', 'success')
        else:
            # Create new parent account
            parent = Parent(
                email=email.lower(),
                name=name,
                oauth_provider='google',
                oauth_id=google_id,
                profile_picture=picture
            )
            db.session.add(parent)
            db.session.commit()

            login_user(parent, remember=True)
            flash(f'Welcome, {parent.name}! Your account has been created.', 'success')

        return redirect(url_for('parent.dashboard'))

    except Exception as e:
        flash(f'Authentication failed: {str(e)}', 'error')
        return redirect(url_for('auth.login'))


@auth_bp.route('/logout')
def logout():
    """Logout current user"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('main.index'))


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password page (placeholder)"""
    if current_user.is_authenticated:
        return redirect(url_for('parent.dashboard'))

    form = ForgotPasswordForm()
    if form.validate_on_submit():
        # TODO: Implement password reset email functionality
        flash('Password reset functionality will be available soon. Please contact support.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('auth/forgot_password.html', form=form)
