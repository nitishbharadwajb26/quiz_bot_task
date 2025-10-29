
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(message, current_question_id, session):
    """
    Records the user's answer for the current question, validates it,
    and updates the quiz state (e.g., score, current question index).
    """
    # If there's no current question (first interaction), skip recording
    if current_question_id is None:
        return True, None

    # Validate that the message is not empty
    if not message or message.strip() == "":
        return False, "Please provide an answer."

    # Get the current question
    if current_question_id >= len(PYTHON_QUESTION_LIST):
        return False, "Invalid question ID."

    current_question = PYTHON_QUESTION_LIST[current_question_id]
    correct_answer = current_question['answer']
    user_answer = message.strip()

    # Initialize session data if not exists
    if 'answers' not in session:
        session['answers'] = {}
    if 'score' not in session:
        session['score'] = 0

    # Store the user's answer
    session['answers'][current_question_id] = user_answer

    # Check if the answer is correct
    if user_answer.lower() == correct_answer.lower():
        session['score'] += 1

    return True, None


def get_next_question(current_question_id):
    """
    Retrieves and formats the next question to be presented to the user.
    Returns the question string or a message indicating the quiz is finished.
    """
    # Determine the next question ID
    if current_question_id is None:
        next_question_id = 0
    else:
        next_question_id = current_question_id + 1

    # Check if there are more questions
    if next_question_id < len(PYTHON_QUESTION_LIST):
        question_data = PYTHON_QUESTION_LIST[next_question_id]
        question_text = question_data['question_text']
        options = question_data['options']

        # Format the question with options
        options_str = "\n".join([f"{i+1}. {option}" for i, option in enumerate(options)])
        formatted_question = f"{question_text}\n\n{options_str}"

        return formatted_question, next_question_id
    else:
        # No more questions
        return None, None


def generate_final_response(session):
    """
    Generates the final response message for the user, summarizing their quiz performance.
    """
    total_questions = len(PYTHON_QUESTION_LIST)
    score = session.get('score', 0)

    percentage = (score / total_questions) * 100 if total_questions > 0 else 0

    # Generate performance message
    if percentage >= 80:
        performance = "Excellent work! 🎉"
    elif percentage >= 60:
        performance = "Good job! 👍"
    elif percentage >= 40:
        performance = "Not bad, but there's room for improvement. 📚"
    else:
        performance = "Keep practicing! 💪"

    return f"Quiz completed!\n\nYour score: {score} out of {total_questions}\nPercentage: {percentage:.1f}%\n\n{performance}"
