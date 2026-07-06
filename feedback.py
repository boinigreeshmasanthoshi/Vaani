import re
import difflib


def _clean(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    return text


def _detect_repeated_words(text):
    """A simple, real stutter-detector: consecutive duplicate words."""
    words = text.lower().split()
    repeats = []
    for i in range(1, len(words)):
        if words[i] == words[i - 1]:
            repeats.append(words[i])
    return repeats


# Common English contraction / informal-speech fixes.
_COMMON_FIXES = {
    "i": "I",
    "im": "I'm",
    "dont": "don't",
    "doesnt": "doesn't",
    "cant": "can't",
    "wont": "won't",
    "isnt": "isn't",
    "arent": "aren't",
    "didnt": "didn't",
    "youre": "you're",
    "theyre": "they're",
    "thats": "that's",
    "whats": "what's",
    "hows": "how's",
    "lets": "let's",
}


def correct_grammar(text):
    """
    Lightweight, rule-based cleanup of the user's transcribed speech.

    This is NOT a full grammar checker (that would need an external API),
    but it removes the most common speech-to-text artifacts: collapses
    repeated/stuttered words, drops filler words, fixes a handful of common
    contractions/casing issues, and adds sentence-ending punctuation and
    capitalization.

    Works best for English. For other languages it still removes repeated
    words and tidies up spacing/punctuation, but won't fix deeper grammar.
    """
    if not text:
        return text

    words = text.split()

    # 1. Collapse consecutive duplicate words (stutter repair)
    deduped = []
    for w in words:
        if not deduped or w.lower() != deduped[-1].lower():
            deduped.append(w)
    words = deduped

    # 2. Drop common filler words
    fillers = {"um", "uh", "umm", "uhh", "er", "erm"}
    words = [w for w in words if w.lower() not in fillers]

    # 3. Apply common contraction/casing fixes (word-by-word, English only)
    fixed_words = []
    for w in words:
        lower_w = re.sub(r"[^\w]", "", w.lower())
        if lower_w in _COMMON_FIXES:
            fixed_words.append(_COMMON_FIXES[lower_w])
        else:
            fixed_words.append(w)
    words = fixed_words

    if not words:
        return text

    corrected = " ".join(words)

    # 4. Capitalize the first letter of the sentence (Latin script only)
    if corrected[0].isalpha() and corrected[0].isascii():
        corrected = corrected[0].upper() + corrected[1:]

    # 5. Ensure the sentence ends with punctuation
    question_starters = ("how", "what", "where", "when", "why", "who", "which", "is", "are", "do", "does", "can", "could", "will")
    if corrected[-1] not in ".?!":
        first_word = words[0].lower()
        if first_word in question_starters:
            corrected += "?"
        else:
            corrected += "."

    return corrected


def analyze_speech_audio(transcribed_text, target_phrase):
    """
    Compares what the user actually said (transcribed_text) against the
    target phrase they were asked to say, and produces real scores.

    Returns: report (str), pronunciation_score (int), fluency_score (int),
             grammar_score (int), needs_retry (bool), corrected_text (str)
    """
    clean_said = _clean(transcribed_text)
    clean_target = _clean(target_phrase)

    # --- Pronunciation: character-level similarity to the target phrase ---
    pronunciation_score = round(
        difflib.SequenceMatcher(None, clean_said, clean_target).ratio() * 100
    )

    # --- Fluency: penalize detected stutter/repetitions ---
    repeats = _detect_repeated_words(transcribed_text)
    fluency_score = max(40, 100 - len(repeats) * 20)

    # --- Grammar: word-order similarity to the target phrase ---
    said_words = clean_said.split()
    target_words = clean_target.split()
    grammar_score = round(
        difflib.SequenceMatcher(None, said_words, target_words).ratio() * 100
    )

    # --- Pinpoint which word(s) were off ---
    said_word_list = transcribed_text.split()
    target_word_list = target_phrase.split()
    sm = difflib.SequenceMatcher(
        None,
        [w.lower() for w in said_word_list],
        [w.lower() for w in target_word_list],
    )
    errors = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            said_chunk = " ".join(said_word_list[i1:i2]) or "—"
            expected_chunk = " ".join(target_word_list[j1:j2]) or "—"
            errors.append((said_chunk, expected_chunk))

    needs_retry = pronunciation_score < 60 or fluency_score < 60
    corrected_text = correct_grammar(transcribed_text)

    # --- Build the report ---
    report = f"""
### 📝 1. Transcription Result
* **You said**: "{transcribed_text}"
* **Target phrase**: "{target_phrase}"
* **Corrected version of what you said**: "{corrected_text}"

### 🎙️ 2. Pronunciation & Fluency Diagnostics
* **Pronunciation Match**: {pronunciation_score}%
* **Fluency Score**: {fluency_score}%
"""

    if repeats:
        repeated_words = ", ".join(sorted(set(repeats)))
        report += f"* ⚠️ **Stutter Block Detected**: repeated word(s) — {repeated_words}\n"
    else:
        report += "* ✅ No repeated/stuttered words detected.\n"

    report += "\n### 🔍 3. Pronunciation Errors\n"
    if errors:
        for said_chunk, expected_chunk in errors:
            report += f'* You said **"{said_chunk}"**, expected **"{expected_chunk}"**\n'
    else:
        report += "* ✅ No pronunciation errors detected — great job!\n"

    grammar_status = (
        "Sentence structure matches the expected phrase well."
        if grammar_score >= 70
        else "Sentence structure differs from the expected phrase — review word order."
    )

    report += f"""
### 🧠 4. Grammatical Integrity Check
* **Grammar Score**: {grammar_score}%
* **Status**: {grammar_status}

### 🚀 5. Personalized Therapy Exercises
1. Practice the target phrase slowly, focusing on each syllable.
2. Repeat the phrase 3 times at a steady pace without pausing mid-word.
"""

    if needs_retry:
        report += "\n> 🔁 **Please record your voice again** and try to match the target phrase more closely.\n"

    return report, pronunciation_score, fluency_score, grammar_score, needs_retry, corrected_text