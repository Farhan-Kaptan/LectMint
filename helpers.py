# -------------------------------- youtube_id() -----------------------------------
def youtube_id(url):
    url = url.strip()
    for marker in ["watch?v=", "youtu.be/", "/shorts/"]:
        if marker in url:
            video_id = url.split(marker)[1][:11]
            return video_id if len(video_id) == 11 else None
    return None

# -------------------------------- validate_quiz() -----------------------------------
def validate_quiz(questions):
    good_questions = []
    problems = []

    for cnt, i in enumerate(questions):
        l = len(i["options"])
        if l != 4:
            problems.append(f"Q{cnt + 1}: has {l} options (expected 4)")
            continue
        elif i["correct_index"] not in range(0, 4):
            problems.append(f"Q{cnt + 1}: correct_index {i['correct_index']} is out of range")
            continue
        else:
            uniq_op = set()
            for j in i["options"]:
                uniq_op.add(j.lower().strip())
            if l != len(uniq_op):
                problems.append(f"Q{cnt + 1}: duplicate options")
            else:
                good_questions.append(i)

    return (good_questions, problems)

# -------------------------------- grade_quiz() -----------------------------------
def grade_quiz(questions, answers):
    score = 0
    results = []

    for question, answer in zip(questions, answers):
        correct_answer = question["options"][question["correct_index"]]
        if correct_answer == answer:
            score += 1
            results.append(
                {
                    "chosen":answer,
                    "correct": correct_answer,
                    "is_correct": True
                }
            )
        else:
            results.append(
                {
                    "chosen":answer,
                    "correct": correct_answer,
                    "is_correct": False
                }
            )
    return (score, results)

# -------------------------------- friendly_error() -----------------------------------
def friendly_error(error):
    text = str(error).lower()
    if any(word in text for word in ["429", "quota", "resource_exhausted"]):
        return "Too many requests. Wait a minute and try again."
    if any(word in text for word in ["private", "unlisted", "permission", "not found", "400"]):
        return "Couldn't read this video. Make sure it's a public YouTube video."
    return "Something went wrong: " + str(error)

# -------------------------------- summarize_log() -----------------------------------
def summarize_log(log):
    if(len(log) == 0):
        return (0, 0, 0)
    total_tokens = 0
    total_seconds = 0
    for i in log:
        total_seconds += i["seconds"]
        total_tokens += (i["input_tokens"] + i["output_tokens"])
    return (len(log), total_tokens, round(total_seconds, 1))

# ---------------------------------- timestamp_to_seconds() ------------------------------
def timestamp_to_seconds(ts):
    try:
        ts = ts.strip()
        ts = ts.split(":")
        if len(ts) == 1:
            return int(ts[0])
        if len(ts) == 2:
            return (int(ts[0]) * 60) + int(ts[1])
        if len(ts) == 3:
            return ((int(ts[0])) * 3600) + (int(ts[1]) * 60) + int(ts[2])
        return 0
    except:
        return 0