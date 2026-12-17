import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "while", "is", "am", "are",
    "was", "were", "be", "been", "being", "to", "of", "in", "on", "for", "with",
    "as", "by", "at", "from", "that", "this", "it", "its", "into", "about",
    "than", "then", "so", "such", "their", "there", "here", "have", "has", "had",
    "do", "does", "did", "will", "would", "should", "can", "could", "may", "might",
    "not", "no", "yes", "you", "your", "yours", "we", "our", "ours", "they", "them",
    "he", "him", "his", "she", "her", "hers", "i", "me", "my", "mine"
}


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> list[str]:
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


def preprocess_text(text: str) -> str:
    cleaned = clean_text(text)
    tokens = tokenize(cleaned)
    filtered_tokens = [
        token for token in tokens
        if token not in STOP_WORDS and len(token) > 1
    ]
    return " ".join(filtered_tokens)


def extract_keywords(text: str) -> set:
    processed = preprocess_text(text)
    return set(processed.split())


def calculate_similarity_score(resume_text: str, job_description_text: str) -> float:
    documents = [resume_text, job_description_text]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(documents)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(similarity * 100, 2)


def calculate_keyword_match_score(resume_text: str, job_description_text: str) -> tuple[float, list[str], list[str]]:
    resume_keywords = extract_keywords(resume_text)
    jd_keywords = extract_keywords(job_description_text)

    if not jd_keywords:
        return 0.0, [], []

    matched_keywords = sorted(list(resume_keywords.intersection(jd_keywords)))
    missing_keywords = sorted(list(jd_keywords - resume_keywords))

    keyword_score = (len(matched_keywords) / len(jd_keywords)) * 100
    return round(keyword_score, 2), matched_keywords, missing_keywords


def calculate_final_ats_score(similarity_score: float, keyword_score: float) -> float:
    final_score = (0.6 * similarity_score) + (0.4 * keyword_score)
    return round(final_score, 2)


def classify_score(score: float) -> str:
    if score < 40:
        return "Low Match"
    elif score < 70:
        return "Moderate Match"
    else:
        return "Strong Match"


def generate_suggestions(
    final_score: float,
    similarity_score: float,
    keyword_score: float,
    missing_keywords: list[str]
) -> list[str]:
    suggestions = []

    if final_score < 40:
        suggestions.append("Your resume is weakly aligned with the job description.")
        suggestions.append("Add more role-specific technical skills and keywords.")
    elif final_score < 70:
        suggestions.append("Your resume has moderate alignment but needs improvement.")
        suggestions.append("Improve project descriptions and highlight relevant tools.")
    else:
        suggestions.append("Your resume is strongly aligned with the job description.")
        suggestions.append("Refine formatting and add measurable achievements for stronger impact.")

    if similarity_score < 50:
        suggestions.append("Your resume content is semantically different from the job description. Improve wording based on the role requirements.")

    if keyword_score < 50:
        suggestions.append("Your resume is missing many important keywords from the job description.")

    if missing_keywords:
        top_missing = ", ".join(missing_keywords[:8])
        suggestions.append(f"Consider adding these keywords if relevant: {top_missing}")

    return suggestions