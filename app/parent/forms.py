"""Parent dashboard forms"""
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, ValidationError
from app.models import Child


class AddChildForm(FlaskForm):
    """Form for adding a new child"""

    name = StringField('Child\'s Name', validators=[
        DataRequired(),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters')
    ])

    age = IntegerField('Age', validators=[
        DataRequired(),
        NumberRange(min=3, max=12, message='Age must be between 3 and 12')
    ])

    avatar_choice = SelectField('Choose Avatar', choices=[
        ('bear', 'Bear'),
        ('cat', 'Cat'),
        ('dog', 'Dog'),
        ('rabbit', 'Rabbit'),
        ('elephant', 'Elephant'),
        ('lion', 'Lion')
    ], validators=[DataRequired()])

    submit = SubmitField('Add Child')


class EditChildForm(FlaskForm):
    """Form for editing a child profile"""

    name = StringField('Child\'s Name', validators=[
        DataRequired(),
        Length(min=2, max=100, message='Name must be between 2 and 100 characters')
    ])

    age = IntegerField('Age', validators=[
        DataRequired(),
        NumberRange(min=3, max=12, message='Age must be between 3 and 12')
    ])

    avatar_choice = SelectField('Choose Avatar', choices=[
        ('bear', 'Bear'),
        ('cat', 'Cat'),
        ('dog', 'Dog'),
        ('rabbit', 'Rabbit'),
        ('elephant', 'Elephant'),
        ('lion', 'Lion')
    ], validators=[DataRequired()])

    submit = SubmitField('Save Changes')
