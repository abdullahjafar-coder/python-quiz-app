import random

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

QUIZ_LENGTH = 10      # how many questions in one quiz
TIME_LIMIT = 30       # seconds per question

# List of dictionaries. Each question has:
#   "options" -> a tuple of 4 choices (they never change)
#   "answer"  -> the index (0 to 3) of the correct option
QUESTIONS = [
    {"question": "Which keyword is used to create a function in Python?",
     "options": ("def", "function", "fun", "define"), "answer": 0},
    {"question": "What is the output of print(type(5))?",
     "options": ("<class 'int'>", "<class 'float'>", "<class 'str'>", "<class 'number'>"), "answer": 0},
    {"question": "Which of these is a tuple?",
     "options": ("[1, 2, 3]", "(1, 2, 3)", "{1, 2, 3}", "{'a': 1}"), "answer": 1},
    {"question": "Which symbol starts a single-line comment in Python?",
     "options": ("#", "//", "/*", "--"), "answer": 0},
    {"question": "What is the output of len([10, 20, 30])?",
     "options": ("2", "3", "4", "30"), "answer": 1},
    {"question": "Which data type stores data as key-value pairs?",
     "options": ("list", "tuple", "dictionary", "string"), "answer": 2},
    {"question": "What is the output of 7 // 2 ?",
     "options": ("3.5", "3", "4", "2"), "answer": 1},
    {"question": "What is the output of 2 ** 3 ?",
     "options": ("6", "5", "8", "9"), "answer": 2},
    {"question": "Which block is used to handle errors in Python?",
     "options": ("try ... except", "if ... else", "for ... in", "def ... return"), "answer": 0},
    {"question": "Which error occurs when you run int('abc')?",
     "options": ("ZeroDivisionError", "ValueError", "TypeError", "NameError"), "answer": 1},
    {"question": "Which error occurs when you run 10 / 0 ?",
     "options": ("ZeroDivisionError", "ValueError", "IndexError", "KeyError"), "answer": 0},
    {"question": "Which loop keeps running as long as its condition is True?",
     "options": ("for", "while", "if", "def"), "answer": 1},
    {"question": "What does range(3) give?",
     "options": ("1, 2, 3", "0, 1, 2", "0, 1, 2, 3", "1, 2"), "answer": 1},
    {"question": "Which method adds an item at the end of a list?",
     "options": ("add()", "append()", "insert_end()", "push()"), "answer": 1},
    {"question": "Can you change a tuple after creating it?",
     "options": ("Yes, always", "No, tuples are immutable", "Only the first item", "Only with append()"), "answer": 1},
    {"question": "What is the output of 'Python'[0] ?",
     "options": ("P", "y", "n", "Python"), "answer": 0},
    {"question": "What is recursion?",
     "options": ("A function that calls itself", "A type of loop only for lists",
                 "A way to handle errors", "A method of dictionaries"), "answer": 0},
    {"question": "Which is the correct way to start an if statement?",
     "options": ("if x > 5:", "if (x > 5) then", "if x > 5 then:", "if x > 5 { }"), "answer": 0},
    {"question": "How do you get the value of the key 'name' from a dictionary d?",
     "options": ("d('name')", "d['name']", "d{'name'}", "d.name()"), "answer": 1},
    {"question": "What is the output of print('Hi' * 2) ?",
     "options": ("HiHi", "Hi 2", "Hi Hi", "Error"), "answer": 0},
    {"question": "Which keyword sends a value back from a function?",
     "options": ("return", "give", "output", "send"), "answer": 0},
    {"question": "What is the output of 10 % 3 ?",
     "options": ("3", "1", "0", "10"), "answer": 1},
    {"question": "Which keyword skips the rest of the current loop round and goes to the next one?",
     "options": ("break", "skip", "continue", "pass"), "answer": 2},
    {"question": "Which keyword stops a loop completely?",
     "options": ("stop", "exit", "break", "continue"), "answer": 2},
    {"question": "What is the output of bool(0) ?",
     "options": ("True", "False", "0", "Error"), "answer": 1},
    {"question": "How do you create an empty list?",
     "options": ("[]", "()", "{}", "<>"), "answer": 0},
    {"question": "Which function reads text typed by the user?",
     "options": ("input()", "read()", "scan()", "get()"), "answer": 0},
    {"question": "What is the output of len('Hello') ?",
     "options": ("4", "5", "6", "Error"), "answer": 1},
    {"question": "What is the 'base case' in recursion?",
     "options": ("The condition that stops the recursion", "The first line of the program",
                 "An error message", "A loop inside the function"), "answer": 0},
    {"question": "What is the output of print(3 + 4 * 2) ?",
     "options": ("14", "11", "10", "24"), "answer": 1},
    {"question": "Which method returns all the keys of a dictionary d?",
     "options": ("d.keys()", "d.allkeys()", "d.key()", "d.names()"), "answer": 0},
    {"question": "What is the output of print(list(range(1, 6))) ?",
     "options": ("[1, 2, 3, 4, 5]", "[1, 2, 3, 4, 5, 6]", "[0, 1, 2, 3, 4, 5]", "[2, 3, 4, 5]"), "answer": 0},
    {"question": "In Python, are the variables 'name' and 'Name' the same?",
     "options": ("Yes, the same variable", "No, they are different variables",
                 "Only inside functions", "It gives an error"), "answer": 1},
    {"question": "Which of these is a valid variable name?",
     "options": ("2name", "my-name", "my_name", "my name"), "answer": 2},
]


# ---------- Functions ----------

def pick_questions():
    """Choose QUIZ_LENGTH different questions at random (new set every time)."""
    return random.sample(range(len(QUESTIONS)), QUIZ_LENGTH)


def parse_numbers(text):
    """try/except: '3,7,1' -> [3, 7, 1]. Raises ValueError if text is not numbers."""
    numbers = []
    for part in text.split(","):
        part = part.strip()
        if part == "":
            continue
        numbers.append(int(part))   # int() raises ValueError for bad text
    return numbers


def read_state(form):
    """Read the quiz state from the hidden form fields. Returns None if anything is wrong."""
    try:
        ids = parse_numbers(form.get("ids", ""))
        answers = parse_numbers(form.get("answers", ""))
    except ValueError:
        return None

    if len(ids) != QUIZ_LENGTH or len(set(ids)) != QUIZ_LENGTH:
        return None
    for question_id in ids:
        if question_id < 0 or question_id >= len(QUESTIONS):
            return None
    for choice in answers:
        if choice < -1 or choice > 3:
            return None
    return ids, answers


def read_choice(form):
    """The option the user picked (0-3), or -1 if nothing was picked (time up)."""
    try:
        choice = int(form.get("choice", ""))
    except ValueError:
        return -1
    if choice < 0 or choice > 3:
        return -1
    return choice


def build_review(ids, answers):
    """Make a list of dictionaries: one per question, with the user's answer and the right answer."""
    review = []
    for position in range(len(ids)):
        question = QUESTIONS[ids[position]]
        choice = answers[position]
        correct_text = question["options"][question["answer"]]
        if choice == -1:
            chosen_text = None
        else:
            chosen_text = question["options"][choice]
        review.append({
            "number": position + 1,
            "question": question["question"],
            "chosen": chosen_text,
            "correct": correct_text,
            "is_correct": choice == question["answer"],
        })
    return review


def count_correct(review):
    """Recursion: count the correct answers in the list."""
    if len(review) == 0:
        return 0
    first = 1 if review[0]["is_correct"] else 0
    return first + count_correct(review[1:])


def get_message(score, total):
    """if / elif / else: a message for the final score."""
    percentage = score / total * 100
    if percentage >= 90:
        return "Excellent work!"
    elif percentage >= 70:
        return "Very good!"
    elif percentage >= 50:
        return "Good effort. Keep practicing!"
    else:
        return "Keep learning, you will get better!"


# ---------- HTML page ----------

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Python Quiz</title>
  <style>
    :root { --paper:#fbfaf7; --ink:#1b2a41; --muted:#5c6b80; --line:#d9dde3; --ok:#1d7a4d; --bad:#b3261e; --accent:#2b4c7e; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: Georgia, "Times New Roman", serif; background:var(--paper); color:var(--ink); line-height:1.6; }
    main { max-width: 720px; margin:0 auto; padding:32px 20px 64px; }
    h1 { font-size:2rem; margin:0 0 4px; }
    p.sub { margin:0 0 24px; color:var(--muted); }
    .card { background:#fff; border:1px solid var(--line); border-radius:6px; padding:22px 24px; }
    label.field { display:block; font-weight:bold; margin-bottom:6px; }
    input[type=text] { width:100%; padding:10px 12px; font:inherit; border:1px solid var(--line); border-radius:4px; }
    button { margin-top:16px; font:inherit; font-weight:bold; padding:10px 24px; background:var(--ink); color:#fff; border:0; border-radius:4px; cursor:pointer; }
    button:focus-visible, input:focus-visible { outline:3px solid #4a7bd0; outline-offset:2px; }
    .error { background:#fdecea; border-left:4px solid var(--bad); padding:8px 14px; margin-bottom:16px; }
    .rules { margin:18px 0 0; padding-left:20px; color:var(--muted); }
    .top { display:flex; justify-content:space-between; align-items:baseline; font-weight:bold; margin-bottom:8px; }
    .timer { font-variant-numeric: tabular-nums; }
    .timer.low { color:var(--bad); }
    .bar { height:8px; background:var(--line); border-radius:4px; overflow:hidden; margin-bottom:20px; }
    .bar div { height:100%; width:100%; background:var(--accent); }
    .bar.low div { background:var(--bad); }
    fieldset { border:0; padding:0; margin:0; }
    legend { font-size:1.25rem; font-weight:bold; margin-bottom:14px; padding:0; }
    .option { display:flex; gap:12px; align-items:center; padding:12px 14px; margin-bottom:10px; border:1px solid var(--line); border-radius:6px; cursor:pointer; }
    .option:hover { border-color:var(--accent); }
    .option:has(input:checked) { border-color:var(--accent); background:#eef3fa; font-weight:bold; }
    .option input { width:18px; height:18px; flex:none; }
    .score { font-size:2.4rem; font-weight:bold; margin:0; }
    .summary { color:var(--muted); margin:2px 0 24px; }
    .review { margin-top:18px; padding:16px 18px; background:#fff; border:1px solid var(--line); border-left-width:5px; border-radius:6px; }
    .review.right { border-left-color:var(--ok); }
    .review.wrong { border-left-color:var(--bad); }
    .review h3 { font-size:1.05rem; margin:0 0 8px; }
    .review p { margin:2px 0; overflow-wrap:anywhere; }
    .tag { font-weight:bold; }
    .tag.right { color:var(--ok); }
    .tag.wrong { color:var(--bad); }
    a.again { display:inline-block; margin-top:24px; padding:10px 24px; background:var(--ink); color:#fff; border-radius:4px; font-weight:bold; text-decoration:none; }
  </style>
</head>
<body>
<main>
  <h1>Python Quiz</h1>

  {% if page == 'home' %}
    <p class="sub">Test what you have learned in Python.</p>
    <form class="card" method="post" action="/start">
      {% if error %}<div class="error" role="alert">{{ error }}</div>{% endif %}
      <label class="field" for="name">What is your name?</label>
      <input type="text" id="name" name="name" maxlength="30" value="{{ name }}" autocomplete="off" required autofocus>
      <ul class="rules">
        <li>{{ total }} questions, all about Python.</li>
        <li>{{ limit }} seconds for each question.</li>
        <li>When time ends, the next question comes automatically.</li>
        <li>Pick only one option for each question.</li>
      </ul>
      <button type="submit">Start Quiz</button>
    </form>

  {% elif page == 'question' %}
    <p class="sub">Good luck, {{ name }}!</p>
    <form class="card" method="post" action="/quiz" id="quiz-form">
      <input type="hidden" name="name" value="{{ name }}">
      <input type="hidden" name="ids" value="{{ ids }}">
      <input type="hidden" name="answers" value="{{ answers }}">
      <input type="hidden" name="index" value="{{ index }}">

      <div class="top">
        <span>Question {{ index + 1 }} of {{ total }}</span>
        <span class="timer" id="timer">Time left: {{ limit }}s</span>
      </div>
      <div class="bar" id="bar"><div id="bar-fill"></div></div>

      <fieldset>
        <legend>{{ question.question }}</legend>
        {% for option in question.options %}
          <label class="option">
            <input type="radio" name="choice" value="{{ loop.index0 }}" required>
            <span>{{ option }}</span>
          </label>
        {% endfor %}
      </fieldset>

      <button type="submit">{{ 'Finish Quiz' if index + 1 == total else 'Next Question' }}</button>
    </form>

    <script>
      (function () {
        var limit = {{ limit }};
        var deadline = Date.now() + limit * 1000;
        var form = document.getElementById("quiz-form");
        var timer = document.getElementById("timer");
        var bar = document.getElementById("bar");
        var fill = document.getElementById("bar-fill");
        var finished = false;

        form.addEventListener("submit", function () { finished = true; });

        function tick() {
          if (finished) { return; }
          var left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
          timer.textContent = "Time left: " + left + "s";
          fill.style.width = (Math.max(0, deadline - Date.now()) / (limit * 1000) * 100) + "%";
          if (left <= 10) { timer.classList.add("low"); bar.classList.add("low"); }
          if (left <= 0) {
            finished = true;
            form.submit();   // time is up: go to the next question
            return;
          }
          setTimeout(tick, 200);
        }
        tick();
      })();
    </script>

  {% else %}
    <p class="sub">Quiz complete, {{ name }}.</p>
    <p class="score">{{ score }} / {{ total }}</p>
    <p class="summary">{{ message }} &nbsp;Correct: {{ score }} &middot; Wrong: {{ wrong }} &middot; Not answered: {{ skipped }}</p>

    {% for item in review %}
      <div class="review {{ 'right' if item.is_correct else 'wrong' }}">
        <h3>Q{{ item.number }}. {{ item.question }}</h3>
        {% if item.is_correct %}
          <p><span class="tag right">Correct.</span> Your answer: {{ item.chosen }}</p>
          <p>Correct answer: {{ item.correct }}</p>
        {% elif item.chosen is none %}
          <p><span class="tag wrong">Not answered (time was up).</span></p>
          <p>Correct answer: {{ item.correct }}</p>
        {% else %}
          <p><span class="tag wrong">Wrong.</span> Your answer: {{ item.chosen }}</p>
          <p>Correct answer: {{ item.correct }}</p>
        {% endif %}
      </div>
    {% endfor %}

    <a class="again" href="/">Play Again</a>
  {% endif %}
</main>
</body>
</html>
"""


# ---------- Pages ----------

def show_home(error=None, name=""):
    return render_template_string(
        TEMPLATE, page="home", error=error, name=name,
        total=QUIZ_LENGTH, limit=TIME_LIMIT,
    )


def show_question(name, ids, answers):
    index = len(answers)   # the question we are on now
    return render_template_string(
        TEMPLATE, page="question", name=name,
        ids=",".join(str(i) for i in ids),
        answers=",".join(str(a) for a in answers),
        index=index, question=QUESTIONS[ids[index]],
        total=QUIZ_LENGTH, limit=TIME_LIMIT,
    )


def show_result(name, ids, answers):
    review = build_review(ids, answers)
    score = count_correct(review)
    skipped = len([item for item in review if item["chosen"] is None])
    return render_template_string(
        TEMPLATE, page="result", name=name, review=review, score=score,
        wrong=QUIZ_LENGTH - score - skipped, skipped=skipped, total=QUIZ_LENGTH,
        message=get_message(score, QUIZ_LENGTH),
    )


@app.route("/")
def home():
    return show_home()


@app.route("/start", methods=["GET", "POST"])
def start():
    if request.method == "GET":
        return redirect("/")
    name = request.form.get("name", "").strip()
    if name == "":
        return show_home("Please type your name to start.")
    name = name[:30]
    return show_question(name, pick_questions(), [])


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "GET":
        return redirect("/")

    name = request.form.get("name", "").strip()[:30]
    state = read_state(request.form)
    try:
        index = int(request.form.get("index", ""))
    except ValueError:
        index = -1

    # Something is wrong with the data (for example, an old page was re-sent)
    if state is None or name == "" or index != len(state[1]):
        return show_home("Something went wrong. Please start again.", name)

    ids, answers = state
    answers.append(read_choice(request.form))   # -1 means time was up

    if len(answers) < QUIZ_LENGTH:
        return show_question(name, ids, answers)
    return show_result(name, ids, answers)


if __name__ == "__main__":
    app.run(debug=True)
