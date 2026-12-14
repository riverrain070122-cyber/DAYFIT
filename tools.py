from itertools import combinations, product
from pathlib import Path
import numpy as np
import pandas as pd
try:
    import altair as alt
except ImportError:
    alt = None  # Web UI uses the same computed category totals without Altair.

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "places.csv"
SAMPLE_FILES = [ROOT / "data" / "premium_experiences.csv", ROOT / "data" / "additional_places.csv"]

def load_places():
    base = pd.read_csv(DATA)
    required = {"city","name","category","area","cost","rating","stay_hours","indoor","tags","description"}
    if not required.issubset(base.columns):
        raise ValueError("장소 데이터의 필수 열이 부족합니다.")
    if "source_type" not in base: base["source_type"] = "장소 예시"
    frames = [base]
    for path in SAMPLE_FILES:
        if path.exists():
            other = pd.read_csv(path)
            if not required.issubset(other.columns): raise ValueError("추가 데이터의 필수 열이 부족합니다.")
            if "source_type" not in other: other["source_type"] = "가상 데이터"
            frames.append(other)
    places = pd.concat(frames, ignore_index=True)
    indoor = places["indoor"].astype(str).str.lower()
    valid = indoor.isin(["true","false"])
    places["indoor"] = indoor.eq("true")
    for col in ["cost", "rating", "stay_hours"]:
        places[col] = pd.to_numeric(places[col], errors="coerce")
        valid &= np.isfinite(places[col])
    valid &= (places.cost >= 0) & (places.cost % 1 == 0) & places.rating.between(0,5) & (places.stay_hours > 0) & (places.stay_hours <= 14)
    valid &= places.city.isin(["서울","부산","대전"]) & places[list(required)].notna().all(axis=1)
    return places.loc[valid].drop_duplicates(["city","name"]).copy()

def filter_spots(city, budget, preferences="", indoor_only=False, exclude=""):
    df = load_places()
    if city not in {"서울", "부산", "대전"} or budget < 0:
        raise ValueError("도시는 서울·부산·대전 중에서, 예산은 0 이상으로 입력하세요.")
    df = df[df.city.eq(city)]
    if indoor_only:
        df = df[df.indoor]
    blocked = [x.strip() for x in exclude.split(",") if x.strip()]
    if blocked:
        df = df[~df.apply(lambda row: any(x in (str(row["name"]) + str(row["tags"]) + str(row["description"])) for x in blocked), axis=1)]
    terms = [x.strip() for x in preferences.split() if len(x.strip()) > 1]
    df = df.copy()
    df["preference_score"] = df.apply(
        lambda r: sum(t in str(r["tags"]) + str(r["name"]) + str(r["description"]) for t in terms) if terms else 0,
        axis=1)
    return df.sort_values(["preference_score", "rating"], ascending=False)

def _sample_records(frame, limit):
    rows = frame.to_dict("records")
    if len(rows) <= limit:
        return rows
    by_cost = sorted(rows, key=lambda r: float(r["cost"]))
    quantile_count = max(1, limit - 4)
    indexes = np.linspace(0, len(by_cost) - 1, quantile_count, dtype=int)
    chosen = {by_cost[i]["name"]: by_cost[i] for i in indexes}
    top_rated = sorted(rows, key=lambda r: (float(r["rating"]), float(r.get("preference_score", 0))), reverse=True)
    for row in top_rated:
        if len(chosen) >= limit:
            break
        chosen[row["name"]] = row
    return list(chosen.values())

def _is_activity(row):
    if row["category"] in {"놀거리", "체험"}:
        return True
    tags = str(row.get("tags", ""))
    return row["category"] in {"관광", "전시"} and any(
        key in tags for key in ["체험", "놀거리", "산책", "공원", "놀이", "자연"])

def _choose_distinct(pool, chosen, count):
    existing = [set(x["names"]) for x in chosen]
    for plan in pool:
        names = set(plan["names"])
        if all(len(names & other) <= count - 2 for other in existing):
            return plan
    for plan in pool:
        if all(set(plan["names"]) != other for other in existing):
            return plan
    return None

def _matched_evidence(spots, evidence_docs):
    matches = []
    seen = set()
    for row, _role in spots:
        for doc in evidence_docs or []:
            if row["name"] in doc.get("text", ""):
                key = (row["name"], doc.get("source"), doc.get("page"))
                if key not in seen:
                    seen.add(key)
                    matches.append({"place": row["name"], "source": doc.get("source"),
                                    "page": doc.get("page"), "text": doc.get("text", ""), "application": "장소명 직접 일치: 조합 점수 가산 (실제 운영 여부 확인 아님)"})
    return matches

def optimize_itinerary(candidates, budget, count=4, max_hours=10, evidence_docs=None, allow_over=False):
    if count < 4 or count > 6 or budget <= 0:
        return []
    landmarks = _sample_records(candidates[candidates.category.isin(["관광", "전시"])], 16)
    meals = _sample_records(candidates[candidates.category.eq("맛집")], 20)
    activity_rows = [row for row in candidates.to_dict("records") if _is_activity(row)]
    activities = _sample_records(pd.DataFrame(activity_rows), 14) if activity_rows else []
    if not landmarks or len(meals) < 2 or not activities:
        return []

    meal_pairs = list(combinations(meals, 2))
    extra_frame = candidates[~candidates.category.eq("맛집")]
    extras = _sample_records(extra_frame.sort_values(["rating"], ascending=False).head(30), 6)
    extra_sets = [()] if count == 4 else list(combinations(extras, count - 4))
    all_plans = []
    lower, upper = budget * 0.93, (budget * 107 // 100 if allow_over else budget)
    for landmark, activity, pair in product(landmarks, activities, meal_pairs):
        if len({landmark["name"], activity["name"], pair[0]["name"], pair[1]["name"]}) != 4:
            continue
        lunch, dinner = sorted(pair, key=lambda row: float(row["rating"]), reverse=True)
        core = [(lunch, "lunch"), (landmark, "tourism"), (activity, "activity"), (dinner, "dinner")]
        for extra_set in extra_sets:
            spots = core + [(row, "extra") for row in extra_set]
            if len({row["name"] for row, _ in spots}) != count:
                continue
            costs = np.array([float(row["cost"]) for row, _ in spots], dtype=float)
            ratings = np.array([float(row["rating"]) for row, _ in spots], dtype=float)
            stays = np.array([float(row["stay_hours"]) for row, _ in spots], dtype=float)
            prefs = np.array([float(row.get("preference_score", 0)) for row, _ in spots], dtype=float)
            total = float(np.sum(costs))
            elapsed = float(np.sum(stays) + 0.5 * (count - 1))
            if total > upper or elapsed > max_hours:
                continue
            evidence = _matched_evidence(spots, evidence_docs)
            evidence_bonus = min(len(evidence), 2) * 0.12
            score = float(np.mean(ratings) + np.mean(prefs) * 0.15 + evidence_bonus)
            names = [row["name"] for row, _ in spots]
            all_plans.append({
                "score": round(score, 2), "rating": round(float(np.mean(ratings)), 2),
                "evidence": evidence,
                "fit_score": max(0.0, 1.0 - abs(total - budget) / max(budget * 0.07, 1)),
                "total_cost": int(round(total)), "total_hours": round(elapsed, 4),
                "target_range": lower <= total <= upper, "names": names,
                "spots": [{**row, "_plan_role": role} for row, role in spots],
            })
    if not all_plans:
        return []
    all_plans.sort(key=lambda plan: (plan["fit_score"], plan["score"]), reverse=True)
    chosen = []

    above = sorted([p for p in all_plans if budget < p["total_cost"] <= upper],
                   key=lambda p: (p["rating"], p["score"], p["fit_score"]), reverse=True)
    option1 = _choose_distinct(above, chosen, count)
    if option1 is None:
        option1 = _choose_distinct(sorted(all_plans, key=lambda p: (p["rating"], p["score"]), reverse=True), chosen, count)
    if option1:
        option1["alternative"] = "1안 · 평점 우선"
        chosen.append(option1)

    below_band = [p for p in all_plans if p["total_cost"] < budget]
    below_band.sort(key=lambda p: (p["total_cost"], -p["score"]))
    below = below_band or sorted([p for p in all_plans if p["total_cost"] < budget],
                                  key=lambda p: (p["fit_score"], p["rating"]), reverse=True)
    if chosen:
        below.sort(key=lambda p: (p["total_cost"], -p["score"]))
    option3 = _choose_distinct(below, chosen, count)
    if option3:
        option3["alternative"] = "3안 · 절약형"
        chosen.append(option3)

    if len(chosen) >= 2:
        low_cost, high_cost = sorted([chosen[0]["total_cost"], chosen[1]["total_cost"]])
        middle_pool = [p for p in all_plans if low_cost <= p["total_cost"] <= high_cost]
    else:
        middle_pool = all_plans
    midpoint_rating = sum(p["rating"] for p in chosen[:2]) / max(1, len(chosen[:2]))
    middle_pool.sort(key=lambda p: (abs(p["total_cost"] - budget),
                                   abs(p["rating"] - midpoint_rating), -p["score"]))
    option2 = _choose_distinct(middle_pool, chosen, count)
    if option2 is None:
        option2 = _choose_distinct(all_plans, chosen, count)
    if option2:
        option2["alternative"] = "2안 · 균형형"
        chosen.append(option2)

    ordered = []
    high = next((p for p in chosen if p.get("alternative", "").startswith("1안")), None)
    mid = next((p for p in chosen if p.get("alternative", "").startswith("2안")), None)
    low = next((p for p in chosen if p.get("alternative", "").startswith("3안")), None)
    if high: ordered.append(high)
    if mid: ordered.append(mid)
    if low: ordered.append(low)
    return ordered

def build_schedule_table(itinerary):
    if not itinerary:
        return pd.DataFrame()
    plan = itinerary[0]
    role_order = {"lunch": 0, "tourism": 1, "extra_tourism": 2,
                  "activity": 3, "extra_activity": 4, "cafe": 5, "dinner": 6}
    items = []
    for row in plan["spots"]:
        role = row.get("_plan_role", "extra")
        if role == "extra":
            role = "cafe" if row["category"] == "카페" else (
                "extra_activity" if _is_activity(row) else "extra_tourism")
        items.append((row, role))
    items.sort(key=lambda item: role_order.get(item[1], 5))
    labels = {"lunch": "점심 식사", "tourism": "관광지", "extra_tourism": "추가 관광",
              "activity": "놀거리·체험", "extra_activity": "추가 놀거리·체험",
              "cafe": "카페·휴식", "dinner": "저녁 식사"}
    start, schedule = 12.0, []
    def clock(hour):
        minute = int(round(hour * 60))
        return ("다음 날 " if minute >= 1440 else "") + f"{(minute//60)%24:02d}:{minute%60:02d}"
    for index, (row, role) in enumerate(items):
        end = start + float(row["stay_hours"])
        start_text = clock(start)
        end_text = clock(end)
        schedule.append({"순서": index + 1, "일정": labels.get(role, "추가 일정"),
                         "시간": f"{start_text}–{end_text}", "장소": row["name"],
                         "권역": row["area"], "예상비용": int(row["cost"]),
                         "데이터": row.get("source_type", "장소 예시")})
        start = end + 0.5
    return pd.DataFrame(schedule)

def draw_budget_chart(itineraries, budget):
    if not itineraries:
        return None
    rows = []
    for index, plan in enumerate(itineraries, start=1):
        for spot in plan["spots"]:
            category = spot["category"]
            if category == "맛집":
                group = "식사"
            elif category in {"놀거리", "체험"} or _is_activity(spot):
                group = "놀거리·체험"
            elif category == "카페":
                group = "카페·휴식"
            else:
                group = "관광·전시"
            rows.append({"대안": f"{index}안", "항목": group, "예상비용": int(spot["cost"])})
    df = pd.DataFrame(rows).groupby(["대안", "항목"], as_index=False)["예상비용"].sum()
    if alt is None: return df.to_dict("records")
    pie = alt.Chart(df).mark_arc(outerRadius=105).encode(
        theta=alt.Theta("예상비용:Q", stack=True),
        color=alt.Color("항목:N", title="지출 항목"),
        tooltip=["대안:N", "항목:N", alt.Tooltip("예상비용:Q", format=",.0f")]
    ).properties(width=200, height=220)
    return pie.facet(column=alt.Column("대안:N", title=None))
