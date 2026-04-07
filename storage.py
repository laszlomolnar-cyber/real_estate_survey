import json, os
from models import Survey

DATA_DIR = "data/surveys"

def _path(survey_id): return f"{DATA_DIR}/{survey_id}.json"

def save_survey(survey: Survey):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(_path(survey.id), "w", encoding="utf-8") as f:
        json.dump(survey.dict(), f, indent=2)

def load_survey(survey_id: str) -> Survey:
    with open(_path(survey_id), "r", encoding="utf-8") as f:
        data = json.load(f)
    return Survey(**data)
