import math
ALLOWED_TOOLS = {"search_travel_docs", "filter_spots", "optimize_itinerary", "build_schedule_table", "draw_budget_chart"}
MAX_STEPS = 8

def validate_inputs(city, budget, count, max_hours=9):
    if city not in ("서울","부산","대전"): raise ValueError("지원 도시를 선택해 주세요.")
    if type(budget) is not int or not 10000 <= budget <= 120000: raise ValueError("예산은 1만~12만원으로 입력해 주세요.")
    if type(count) is not int or not 4 <= count <= 6: raise ValueError("방문 장소 수는 4~6곳입니다.")
    if type(max_hours) is not int or not 5 <= max_hours <= 14: raise ValueError("여행 시간은 5~14시간입니다.")

def check_permission(tool_name):
    return isinstance(tool_name,str) and tool_name in ALLOWED_TOOLS

def record(log, step, thought, action, observation):
    # Only server-generated messages, never arbitrary model output, user text or exceptions.
    log.append({"단계":step,"판단":thought,"도구":action,"관찰":str(observation)[:500]})

def verify_plan(plan,args):
    spots=plan["spots"]; total=sum(int(s["cost"]) for s in spots)
    hours=sum(float(s["stay_hours"]) for s in spots)+.5*(len(spots)-1)
    ceiling=args["budget"]*107//100 if args["allow_over"] else args["budget"]
    excluded=[x.strip() for x in args["exclude"].split(",") if x.strip()]
    return {"예산 상한":total<=ceiling and total==plan["total_cost"],"장소 수 및 중복":len(spots)==args["count"]==len({s["name"] for s in spots}),"여행 시간":hours<=args["max_hours"] and abs(hours-plan["total_hours"])<=.0001,"선택 도시":all(s["city"]==args["city"] for s in spots),"실내 조건":not args["indoor_only"] or all(s["indoor"] for s in spots),"제외 조건":not any(t in str(s["name"])+str(s["tags"])+str(s["description"]) for t in excluded for s in spots),"평균 평점":abs(round(sum(float(s["rating"]) for s in spots)/len(spots),2)-plan["rating"])<=.01}
