import re

def evaluate_fluency_patterns(transcript_text):
    """
    Analyzes text transcript for physical stuttering/stammering markers
    and maps them to clinical speech therapy treatments.
    """
    if not transcript_text or not isinstance(transcript_text, str):
        return 100, "✨ **Excellent Fluency:** Maintain your natural conversational pacing."

    words = transcript_text.strip().lower().split()
    
    # 1. Clinical Counters
    syllable_repetitions = 0  # e.g., "w-w-what" or "h-hello"
    word_repetitions = 0      # e.g., "going going to"
    total_words = len(words)
    
    if total_words == 0:
        return 100, "Awaiting audio input speech tokens."

    # 2. Scanning Text for Speech Disfluency Blocks
    for i in range(total_words):
        current_word = words[i]
        
        # Check for Syllable Repetitions/Prolongations (e.g., matching "b-b-boy" or "g-greeshma")
        if re.match(r'^[a-zA-Z]-\w+', current_word):
            syllable_repetitions += 1
            continue
            
        # Check for Word Repetitions (e.g., adjacent identical words)
        if i < total_words - 1:
            if current_word == words[i + 1]:
                word_repetitions += 1

    # 3. Calculate Fluency Penalty Scores
    total_disfluencies = syllable_repetitions + word_repetitions
    
    # Deduct points based on the frequency of speech disruptions
    disfluency_rate = (total_disfluencies / total_words) * 100
    fluency_score = max(30, int(100 - (disfluency_rate * 2.5)))

    # 4. Clinical Mapping Engine (Assigning Treatments Based on Data)
    if syllable_repetitions > 0:
        treatment_advice = (
            "⚠️ **Syllable Blocking Detected:**\n"
            "**Treatment Prescription:** *Fluency Shaping (Easy Onsets & Light Contacts)*\n"
            "**Daily Exercise:** Practice releasing a soft puff of air right before starting a word "
            "beginning with a consonant. Do not press your tongue or lips hard against your teeth."
        )
    elif word_repetitions >= 2:
        treatment_advice = (
            "⚠️ **Phrase Repetition Loop Detected:**\n"
            "**Treatment Prescription:** *Stuttering Modification (Cancellations)*\n"
            "**Daily Exercise:** When you find yourself repeating a word, pause completely for 2 seconds. "
            "Relax your jaw muscles, take a slow diaphragmatic belly breath, and finish the sentence rhythmically."
        )
    elif fluency_score < 85:
        treatment_advice = (
            "⚠️ **Unstable Conversational Pacing:**\n"
            "**Treatment Prescription:** *Continuous Phonation & Pausing Techniques*\n"
            "**Daily Exercise:** Read a paragraph into your mirror for 5 minutes daily. Keep your vowels elongated "
            "and only pause your speech at natural punctuation indicators like commas or periods."
        )
    else:
        treatment_advice = (
            "✨ **Fluent Vocal Delivery Pattern:**\n"
            "**Observation:** Your structural flow matches standard speech coordination baselines.\n"
            "**Suggestion:** Keep maintaining a relaxed speech rate under high-stress environments to protect stability."
        )

    return fluency_score, treatment_advice