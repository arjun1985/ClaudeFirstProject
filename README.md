# 🌟 Counting Game - Interactive Learning for Children

A fun and educational web application designed to teach children ages 3 and up how to count from 1 to 100. Built with Flask, featuring interactive games, voice narration, and progress tracking.

## ✨ Features

- **🔢 Progressive Learning**: Step-by-step counting from 1 to 100
- **🎮 Interactive Activities**:
  - Number Recognition
  - Count Objects
  - Number Sequence
  - Counting Practice
- **🎤 Voice Guidance**: Soothing female voice narration (audio files need to be added)
- **👨‍👩‍👧‍👦 Multi-Child Support**: Parents can manage multiple children's profiles
- **⭐ Gamification**: Star-based reward system to motivate learning
- **📊 Progress Tracking**: Detailed analytics for parents to monitor improvement
- **🔐 Secure Authentication**: Email/password and Google OAuth login options
- **🎨 Child-Friendly UI**: Bright colors, large buttons, and simple point-and-click interface

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ClaudeFirstProject
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your configuration
   ```

5. **Initialize the database**
   ```bash
   export FLASK_APP=run.py  # On Windows: set FLASK_APP=run.py
   flask db upgrade
   ```

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Open in browser**
   ```
   http://localhost:5000
   ```

## 🎮 How to Use

### For Parents

1. **Create Account**: Register using email/password or Google OAuth
2. **Add Children**: Create profiles for each child with name, age, and avatar
3. **Monitor Progress**: View detailed statistics and progress grids
4. **Track Performance**: See stars earned, completion percentage, and session history

### For Children

1. **Select Profile**: Parent selects child profile
2. **Choose Activity**: Start learning or view progress
3. **Play Games**: Complete interactive counting activities
4. **Earn Stars**: Get rewarded for correct answers
5. **Celebrate Milestones**: Special celebrations every 10 numbers

## 📁 Project Structure

```
ClaudeFirstProject/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # Database models
│   ├── routes.py             # Main routes
│   ├── auth/                 # Authentication blueprint
│   ├── parent/               # Parent dashboard blueprint
│   ├── game/                 # Game logic blueprint
│   ├── api/                  # API endpoints blueprint
│   └── templates/            # HTML templates
├── static/
│   ├── css/                  # Stylesheets
│   ├── js/                   # JavaScript files
│   ├── images/               # Images and avatars
│   └── audio/                # Voice narration and sound effects
├── migrations/               # Database migrations
├── config.py                 # Configuration classes
├── requirements.txt          # Python dependencies
├── run.py                    # Application entry point
└── README.md                 # This file
```

## 🎨 Adding Assets

### Avatar Images

Place avatar PNG images (200x200px) in `static/images/avatars/`:
- bear.png
- cat.png
- dog.png
- rabbit.png
- elephant.png
- lion.png
- default.png

See `static/images/avatars/README.md` for details.

### Audio Files

**Critical for Full Functionality**: This application requires audio files for the voice narration feature.

#### Required Audio Files:

1. **Numbers** (`static/audio/narration/numbers/`)
   - 001.mp3 through 100.mp3 (female voice saying each number)

2. **Instructions** (`static/audio/narration/instructions/`)
   - count_objects.mp3
   - find_number.mp3
   - count_together.mp3

3. **Encouragement** (`static/audio/narration/encouragement/`)
   - excellent.mp3
   - great_job.mp3
   - good_try.mp3

4. **Effects** (`static/audio/effects/`)
   - click.mp3
   - success.mp3
   - error.mp3
   - celebration.mp3

See `static/audio/README.md` for detailed instructions on generating audio files.

#### Quick Audio Generation (Development):

```python
# Install gTTS
pip install gTTS

# Generate number audio files
from gtts import gTTS
for i in range(1, 101):
    tts = gTTS(text=str(i), lang='en', slow=False)
    tts.save(f'static/audio/narration/numbers/{i:03d}.mp3')
```

**Note**: gTTS provides basic quality suitable for testing. For production, use professional voice recording or premium TTS services (Google Cloud TTS, Amazon Polly).

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database
DEV_DATABASE_URL=sqlite:///counting_game_dev.db
DATABASE_URL=postgresql://user:password@localhost/counting_game

# Google OAuth (Optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

### Google OAuth Setup (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google+ API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URIs:
   - `http://localhost:5000/auth/google-callback` (development)
   - `https://yourdomain.com/auth/google-callback` (production)
6. Copy Client ID and Client Secret to `.env`

## 🗃️ Database Models

- **Parent**: User accounts with OAuth support
- **Child**: Child profiles with progress tracking
- **Progress**: Individual number mastery tracking (1-100)
- **GameSession**: Session history and statistics

## 🌐 Deployment

### Heroku Deployment

1. **Install Heroku CLI and login**
   ```bash
   heroku login
   ```

2. **Create Heroku app**
   ```bash
   heroku create your-app-name
   ```

3. **Add PostgreSQL**
   ```bash
   heroku addons:create heroku-postgresql:mini
   ```

4. **Set environment variables**
   ```bash
   heroku config:set FLASK_ENV=production
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set GOOGLE_CLIENT_ID=your-client-id
   heroku config:set GOOGLE_CLIENT_SECRET=your-client-secret
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

6. **Run migrations**
   ```bash
   heroku run flask db upgrade
   ```

### Other Platforms

The application can also be deployed to:
- DigitalOcean App Platform
- AWS Elastic Beanstalk
- Google Cloud Run
- Railway.app

See `Procfile` for production server configuration.

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 🛠️ Development

### Running in Development Mode

```bash
export FLASK_ENV=development
export FLASK_APP=run.py
flask run --debug
```

### Database Migrations

```bash
# Create migration after model changes
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade

# Rollback migration
flask db downgrade
```

### Code Quality

```bash
# Format code
black app/

# Check code style
flake8 app/
```

## 📝 TODO / Future Enhancements

- [ ] Add professional voice narration audio files
- [ ] Implement password reset functionality via email
- [ ] Add more game modes (addition, subtraction basics)
- [ ] Multilingual support (Spanish, French)
- [ ] Offline mode with service workers
- [ ] PDF progress reports for parents
- [ ] Admin dashboard for analytics
- [ ] Mobile app version (React Native)
- [ ] Speech recognition for pronunciation practice
- [ ] Customizable themes and backgrounds

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Flask framework and community
- Bootstrap for responsive design inspiration
- Font Awesome for icons
- All parent and educators who provided feedback

## 📞 Support

For questions or support:
- Open an issue in the GitHub repository
- Contact: [your-email@example.com]

## 🔐 Security

- All passwords are hashed using Werkzeug's security utilities
- CSRF protection enabled via Flask-WTF
- Session security with HTTPOnly and Secure cookies
- OAuth 2.0 for third-party authentication

## 👥 Credits

Developed with ❤️ for children's education.

Special thanks to Claude AI for assistance in development planning and implementation.

---

**Happy Counting! 🎉**
