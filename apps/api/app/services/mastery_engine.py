from collections import defaultdict


class MasteryEngine:
    def __init__(self) -> None:
        self._scores: dict[str, float] = defaultdict(lambda: 50.0)
        self._mistakes: dict[str, int] = defaultdict(int)
        self._asked: dict[str, int] = defaultdict(int)

    def update_from_event(self, concepts: list[str], success: bool, used_hint: bool) -> None:
        for concept in concepts:
            cur = self._scores[concept]
            delta = 7.0 if success else -6.0
            if used_hint:
                delta -= 2.0
            self._scores[concept] = min(100.0, max(0.0, cur + delta))
            if not success:
                self._mistakes[concept] += 1

    def record_question(self, concepts: list[str]) -> None:
        for concept in concepts:
            self._asked[concept] += 1

    def weakness_level(self, concept: str) -> str:
        score = float(self._scores.get(concept, 50.0))
        mistakes = int(self._mistakes.get(concept, 0))
        asked = int(self._asked.get(concept, 0))
        if score < 45 or mistakes >= 3:
            return "high"
        if score < 60 or (mistakes >= 2 and asked >= 2):
            return "medium"
        return "low"

    def weakest(self, n: int = 3) -> list[str]:
        items = list(self._scores.items())
        items.sort(key=lambda kv: kv[1])
        return [k for k, _ in items[:n]]

    def snapshot(self) -> dict[str, float]:
        return dict(sorted(self._scores.items(), key=lambda kv: kv[0]))
