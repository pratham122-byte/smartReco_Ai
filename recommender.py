"""Hybrid recommendation engine: TF-IDF content similarity + interaction-based collaborative scoring."""
from collections import defaultdict
from database import get_db

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

class RecommendationEngine:
    def __init__(self):
        self.products = []
        self.content_matrix = None
        self.vectorizer = None
        self.train()

    def refresh(self):
        self.train()

    def train(self):
        db = get_db()
        self.products = [dict(r) for r in db.execute("SELECT * FROM products ORDER BY id").fetchall()]
        self.interactions = [dict(r) for r in db.execute("SELECT * FROM interactions").fetchall()]
        db.close()
        texts = [p["name"] + " " + p["category"] + " " + p["description"] for p in self.products]
        if SKLEARN_AVAILABLE and texts:
            self.vectorizer = TfidfVectorizer(stop_words="english")
            self.content_matrix = self.vectorizer.fit_transform(texts)
            method = "TF-IDF content model + interaction-based collaborative scoring"
        else:
            self.vectorizer = None
            self.content_matrix = None
            method = "Keyword-overlap content model + interaction-based collaborative scoring (install scikit-learn for TF-IDF)"
        return {"status": "trained", "products": len(self.products), "interactions": len(self.interactions),
                "method": method}

    def _content_scores(self, product_id):
        if not self.products:
            return {}
        idx = next((i for i,p in enumerate(self.products) if p["id"] == product_id), None)
        if idx is None:
            return {}
        if self.content_matrix is not None:
            scores = cosine_similarity(self.content_matrix[idx], self.content_matrix).flatten()
            return {p["id"]: float(scores[i]) for i,p in enumerate(self.products)}
        source = set((self.products[idx]["name"] + " " + self.products[idx]["category"] + " " +
                      self.products[idx]["description"]).lower().split())
        result = {}
        for p in self.products:
            words = set((p["name"] + " " + p["category"] + " " + p["description"]).lower().split())
            result[p["id"]] = len(source & words) / max(1, len(source | words))
        return result

    def similar_products(self, product_id, limit=4):
        scores = self._content_scores(product_id)
        return [dict(p, score=round(scores.get(p["id"],0),3)) for p in
                sorted(self.products, key=lambda x: scores.get(x["id"],0), reverse=True)
                if p["id"] != product_id][:limit]

    def recommend_for_user(self, username, limit=8):
        if not self.products:
            return []
        user_events = [e for e in self.interactions if e["username"] == username]
        weights = {"view": 1.0, "like": 3.0, "buy": 5.0}
        profile = defaultdict(float)
        for event in user_events:
            profile[event["product_id"]] += weights.get(event["action"], 1)
        # Collaborative signal: users who interacted with the same products influence scores.
        user_products = set(profile)
        collab = defaultdict(float)
        if user_products:
            by_user = defaultdict(dict)
            for e in self.interactions:
                by_user[e["username"]][e["product_id"]] = max(
                    by_user[e["username"]].get(e["product_id"],0), weights.get(e["action"],1))
            for other, events in by_user.items():
                if other == username:
                    continue
                overlap = user_products.intersection(events)
                if not overlap:
                    continue
                similarity = len(overlap) / ((len(user_products)*len(set(events))) ** 0.5)
                for pid, value in events.items():
                    collab[pid] += similarity * value
        content = defaultdict(float)
        for pid, strength in profile.items():
            for candidate, score in self._content_scores(pid).items():
                content[candidate] += score * strength
        max_content = max(content.values(), default=1) or 1
        max_collab = max(collab.values(), default=1) or 1
        interacted = set(profile)
        ranked = []
        for p in self.products:
            pid = p["id"]
            # Blend normalized content and collaborative signals; popular products are a cold-start fallback.
            score = 0.65*(content[pid]/max_content) + 0.25*(collab[pid]/max_collab)
            popularity = sum(1 for e in self.interactions if e["product_id"] == pid)
            score += 0.10 * (popularity / max(1,len(self.interactions)))
            if pid in interacted:
                score *= 0.15
            ranked.append((score,p))
        ranked.sort(key=lambda item:item[0], reverse=True)
        return [dict(p, score=round(float(s),4), reason=("Based on your activity" if user_events else "Popular starter recommendation"))
                for s,p in ranked[:limit]]
