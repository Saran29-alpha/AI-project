from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def compute_tfidf_similarity(job_desc: str, resumes: List[Tuple[str,str]]) -> List[Dict]:
    corpus = [job_desc] + [text for (_, text) in resumes]
    vect = TfidfVectorizer(stop_words='english', max_df=0.9, min_df=1, ngram_range=(1,2))
    X = vect.fit_transform(corpus)
    job_vec = X[0]
    resume_vecs = X[1:]

    sims = cosine_similarity(job_vec, resume_vecs).flatten()
    feature_names = np.array(vect.get_feature_names_out())

    results = []
    for i, (fname, text) in enumerate(resumes):
        score = float(sims[i]) * 100  # convert similarity to percentage

        rv = resume_vecs[i].toarray().flatten()
        jv = job_vec.toarray().flatten()
        common = rv * jv

        top_idx = common.argsort()[-10:][::-1]
        top_terms = [feature_names[idx] for idx in top_idx if common[idx] > 0]

        results.append({
            "filename": str(fname),
            "score": float("{:.2f}".format(score)),   # force float with 2 decimals
            "top_terms": [str(t) for t in top_terms[:8]]
        })

    results.sort(key=lambda r: r['score'], reverse=True)
    return results
