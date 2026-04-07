from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uuid, datetime

from models import Survey, Room
from storage import save_survey, load_survey
from docx_generator import generate_docx
from transcribe import transcribe_audio

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# --- UI Routes ---
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/surveys/new", response_class=HTMLResponse)
async def new_survey(request: Request):
    survey = Survey(id=str(uuid.uuid4()), created_at=datetime.datetime.now().isoformat(), status="in_progress")
    save_survey(survey)
    return templates.TemplateResponse("survey_wizard.html", {"request": request, "survey": survey.dict()})

# --- API Routes ---
@app.post("/api/surveys")
async def create_survey(height_m: float = Form(...)):
    survey = Survey(id=str(uuid.uuid4()), created_at=datetime.datetime.now().isoformat(), status="in_progress", height_m=height_m)
    save_survey(survey)
    return survey

@app.get("/api/surveys/{survey_id}")
async def get_survey(survey_id: str):
    return load_survey(survey_id)

@app.put("/api/surveys/{survey_id}/complete")
async def complete_survey(survey_id: str):
    survey = load_survey(survey_id)
    survey.status = "completed"
    save_survey(survey)
    path = generate_docx(survey)
    return {"export": path}

@app.get("/api/surveys/{survey_id}/export")
async def get_export(survey_id: str):
    return FileResponse(f"data/exports/{survey_id}.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@app.post("/api/transcribe")
async def api_transcribe_audio(file: bytes = Form(...)):
    text = transcribe_audio(file)
    return {"text": text}
from fastapi import Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# Új lépés – helyiségek rögzítése
@app.post("/api/surveys", response_class=HTMLResponse)
async def survey_step(request: Request, height_m: float = Form(...)):
    survey = Survey(
        id=str(uuid.uuid4()),
        created_at=datetime.datetime.now().isoformat(),
        status="in_progress",
        height_m=height_m
    )
    save_survey(survey)
    html = f"""
    <h3>Helyiségek rögzítése (belmagasság {height_m:.2f} m)</h3>
    <form hx-post="/api/surveys/{survey.id}/rooms" hx-target="#wizard-content" hx-swap="innerHTML">
        <label>Helyiség neve:</label>
        <input type="text" name="name" required><br>

        <label>Szélesség (m):</label>
        <input type="number" step="0.01" name="width_m" required><br>

        <label>Hosszúság (m):</label>
        <input type="number" step="0.01" name="length_m" required><br>

        <label>Konnektorok:</label>
        <input type="number" step="1" name="sockets_count" value="0"><br>

        <label>Kapcsolók:</label>
        <input type="number" step="1" name="switches_count" value="0"><br>

        <label>Lámpák:</label>
        <input type="number" step="1" name="lights_count" value="0"><br>

        <label>Megjegyzés:</label>
        <input type="text" name="notes"><br>

        <button type="submit">Mentés és új helyiség</button>
    </form>

    <br>
    <form action="/api/surveys/{survey.id}/complete" method="post">
        <button type="submit">Felmérés lezárása</button>
    </form>
    """
    return HTMLResponse(html)
@app.post("/api/surveys/{survey_id}/rooms", response_class=HTMLResponse)
async def add_room(survey_id: str,
                   name: str = Form(...),
                   width_m: float = Form(...),
                   length_m: float = Form(...),
                   sockets_count: int = Form(0),
                   switches_count: int = Form(0),
                   lights_count: int = Form(0),
                   notes: str = Form("")):
    survey = load_survey(survey_id)
    room = Room(
        name=name,
        width_m=width_m,
        length_m=length_m,
        sockets_count=sockets_count,
        switches_count=switches_count,
        lights_count=lights_count,
        notes=notes
    )
    survey.rooms.append(room)
    save_survey(survey)

    return f"""
    <p><b>{room.name}</b> mentve ({room.floor_area_m2:.2f} m²). Új helyiség hozzáadva!</p>
    <button hx-get='/surveys/new' hx-swap='outerHTML'>Új felmérés indítása</button>
    """
@app.post("/api/surveys/step", response_class=HTMLResponse)
async def api_survey_step(height_m: float = Form(...)):
    survey = Survey(
        id=str(uuid.uuid4()),
        created_at=datetime.datetime.now().isoformat(),
        status="in_progress",
        height_m=height_m
    )
    save_survey(survey)

    # HTML-t ad vissza: ez a következő lépés (helyiség bevitel)
    return f"""
    <h3>Helyiségek rögzítése (belmagasság {height_m:.2f} m)</h3>
    <form hx-post='/api/surveys/{survey.id}/rooms'
          hx-target='#wizard-content'
          hx-swap='innerHTML'>

        <label>Helyiség neve:</label>
        <input type='text' name='name' required><br>

        <label>Szélesség (m):</label>
        <input type='number' step='0.01' name='width_m' required><br>

        <label>Hosszúság (m):</label>
        <input type='number' step='0.01' name='length_m' required><br>

        <label>Konnektorok:</label>
        <input type='number' step='1' name='sockets_count' value='0'><br>

        <label>Kapcsolók:</label>
        <input type='number' step='1' name='switches_count' value='0'><br>

        <label>Lámpák:</label>
        <input type='number' step='1' name='lights_count' value='0'><br>

        <label>Megjegyzés:</label>
        <input type='text' name='notes'><br><br>

        <button type='submit'>Mentés</button>
    </form>
    """


