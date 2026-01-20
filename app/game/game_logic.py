"""Game logic and counting activities"""
import random


class CountingGame:
    """Main counting game engine"""

    def __init__(self, child_level=1):
        """Initialize game with child's current level"""
        self.child_level = child_level

    def get_next_number(self, mastered_numbers):
        """Determine next number to practice"""
        # Start from child's current level
        for num in range(self.child_level, 101):
            if num not in mastered_numbers:
                return num
        # If all numbers up to 100 are mastered, review random unmastered
        unmastered = [i for i in range(1, 101) if i not in mastered_numbers]
        return random.choice(unmastered) if unmastered else 1

    def generate_number_recognition_activity(self, number):
        """
        Activity 1: Number Recognition
        Show the number, play audio, child clicks to continue
        """
        return {
            'activity_type': 'number_recognition',
            'number': number,
            'display_text': str(number),
            'instruction': f'This is the number {number}',
            'audio_file': f'/static/audio/narration/numbers/{number:03d}.mp3'
        }

    def generate_count_objects_activity(self, number):
        """
        Activity 2: Count Objects
        Show N objects, child must select the correct number from choices
        """
        # Generate wrong answers (nearby numbers)
        wrong_answers = []
        possible_wrongs = [n for n in range(max(1, number - 3), min(101, number + 4)) if n != number]
        wrong_answers = random.sample(possible_wrongs, min(3, len(possible_wrongs)))

        # Create choices and shuffle
        choices = [number] + wrong_answers
        random.shuffle(choices)

        # Determine object type
        object_types = ['apple', 'star', 'balloon', 'flower', 'heart', 'butterfly']
        object_type = random.choice(object_types)

        return {
            'activity_type': 'count_objects',
            'number': number,
            'object_type': object_type,
            'object_count': number,
            'choices': choices,
            'correct_answer': number,
            'instruction': f'How many {object_type}s do you see?',
            'audio_file': f'/static/audio/narration/instructions/count_objects.mp3'
        }

    def generate_number_sequence_activity(self, number):
        """
        Activity 3: Number Sequence
        Show sequence with missing number (e.g., 7, 8, ?, 10)
        """
        # Determine position of missing number (before, middle, after)
        position = random.choice(['before', 'middle', 'after'])

        if position == 'before':
            sequence = ['?', number, number + 1]
            correct_answer = number - 1
        elif position == 'middle':
            sequence = [number - 1, '?', number + 1]
            correct_answer = number
        else:  # after
            sequence = [number - 1, number, '?']
            correct_answer = number + 1

        # Ensure valid range
        correct_answer = max(1, min(100, correct_answer))

        # Generate choices
        wrong_answers = []
        possible_wrongs = [n for n in range(max(1, correct_answer - 3), min(101, correct_answer + 4))
                           if n != correct_answer]
        wrong_answers = random.sample(possible_wrongs, min(3, len(possible_wrongs)))

        choices = [correct_answer] + wrong_answers
        random.shuffle(choices)

        return {
            'activity_type': 'number_sequence',
            'number': number,
            'sequence': sequence,
            'choices': choices,
            'correct_answer': correct_answer,
            'instruction': 'What number is missing?',
            'audio_file': '/static/audio/narration/instructions/find_number.mp3'
        }

    def generate_counting_practice_activity(self, number):
        """
        Activity 4: Counting Practice
        Interactive counting from 1 to number, with audio
        """
        return {
            'activity_type': 'counting_practice',
            'number': number,
            'count_to': number,
            'instruction': f'Let\'s count to {number} together!',
            'audio_file': f'/static/audio/narration/instructions/count_together.mp3'
        }

    def generate_activity_set(self, number):
        """
        Generate a complete set of activities for a number
        Returns all 4 activity types in order
        """
        return [
            self.generate_number_recognition_activity(number),
            self.generate_count_objects_activity(number),
            self.generate_number_sequence_activity(number),
            self.generate_counting_practice_activity(number)
        ]

    def check_answer(self, activity, user_answer):
        """
        Check if user's answer is correct
        Returns (is_correct, feedback_message)
        """
        correct_answer = activity.get('correct_answer')

        if correct_answer is None:
            # Activities without user input (recognition, counting practice)
            return True, "Great job!"

        is_correct = int(user_answer) == int(correct_answer)

        if is_correct:
            feedback_messages = [
                "Excellent!",
                "That's right!",
                "Well done!",
                "Perfect!",
                "You got it!"
            ]
            return True, random.choice(feedback_messages)
        else:
            return False, "Try again!"

    def calculate_stars(self, attempts, correct_on_first_try):
        """
        Calculate stars earned (0-3)
        3 stars: Correct on first try
        2 stars: Correct on second try
        1 star: Correct on third or more tries
        """
        if correct_on_first_try:
            return 3
        elif attempts == 2:
            return 2
        else:
            return 1

    def get_encouragement_audio(self, stars):
        """Get encouragement audio file based on stars earned"""
        if stars == 3:
            return '/static/audio/narration/encouragement/excellent.mp3'
        elif stars == 2:
            return '/static/audio/narration/encouragement/great_job.mp3'
        else:
            return '/static/audio/narration/encouragement/good_try.mp3'

    def should_show_celebration(self, number):
        """Determine if milestone celebration should be shown"""
        # Celebrate every 10 numbers (10, 20, 30, etc.)
        return number % 10 == 0

    def get_difficulty_adjustments(self, child_accuracy):
        """
        Suggest difficulty adjustments based on child's performance
        Returns recommended number range adjustments
        """
        if child_accuracy >= 90:
            return "increase"  # Move forward faster
        elif child_accuracy <= 50:
            return "decrease"  # Review lower numbers
        else:
            return "maintain"  # Keep current pace
