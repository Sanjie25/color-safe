from fastapi import APIRouter, File, UploadFile, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from PIL import Image
import io
from app.services.image_processing import ColorCorrectionService
from app.models.schemas import ColorBlindnessType

router = APIRouter()
templates = Jinja2Templates(directory="templates")
correction_service = ColorCorrectionService()

# Ishihara test data
ISHIHARA_PLATES = [
    {"number": 1, "correct": "12", "options": ["12", "Nothing", "2"]},
    {"number": 2, "correct": "8", "options": ["8", "3", "Nothing"]},
    {"number": 3, "correct": "5", "options": ["6", "5", "Nothing"]},
    {"number": 4, "correct": "29", "options": ["29", "70", "Nothing"]},
    {"number": 5, "correct": "74", "options": ["74", "35", "Nothing"]},
]

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with color blindness types"""
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/ishihara-test", response_class=HTMLResponse)
async def ishihara_test(request: Request):
    """Ishihara color blindness test"""
    return templates.TemplateResponse("ishihara_test.html", {
        "request": request,
        "plates": ISHIHARA_PLATES
    })

@router.get("/info/{cb_type}", response_class=HTMLResponse)
async def info_page(request: Request, cb_type: str):
    """Information page for specific color blindness type"""
    info_data = {
        "protanopia": {
            "title": "Protanopia",
            "subtitle": "Red-Blind",
            "description": "Protanopia is a type of red color blindness where the red cone photoreceptors are absent or non-functional. People with protanopia have difficulty distinguishing between red and green colors, seeing them more as brown or yellow.",
            "stats": {
                "males": "1% of males",
                "females": "0.02% of females",
                "severity": "Complete red-green blindness"
            },
            "symptoms": [
                "Cannot see red colors - appear as dark brown",
                "Green and yellow appear similar",
                "Difficulty reading traffic lights",
                "Problems with color-coded maps and charts",
                "Generally noticed in childhood"
            ],
            "gradient": "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
        },
        "deuteranopia": {
            "title": "Deuteranopia",
            "subtitle": "Green-Blind",
            "description": "Deuteranopia is a type of green color blindness where the green cone photoreceptors are absent or non-functional. This is the most common form of color blindness.",
            "stats": {
                "males": "1% of males",
                "females": "0.01% of females",
                "severity": "Complete red-green blindness"
            },
            "symptoms": [
                "Cannot distinguish green from certain shades of red",
                "Reds appear brownish-yellow",
                "Greens appear beige",
                "Difficulty with traffic lights",
                "Most common type of color blindness"
            ],
            "gradient": "linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)"
        },
        "tritanopia": {
            "title": "Tritanopia",
            "subtitle": "Blue-Yellow Blind",
            "description": "Tritanopia is a rare form of color blindness where the blue cone photoreceptors are absent or non-functional. People with tritanopia have difficulty distinguishing between blue and yellow colors.",
            "stats": {
                "males": "0.001% of males",
                "females": "0.001% of females",
                "severity": "Complete blue-yellow blindness"
            },
            "symptoms": [
                "Cannot distinguish blue from green",
                "Cannot distinguish yellow from red or pink",
                "Blues appear greenish",
                "Yellows and oranges appear pinkish",
                "Extremely rare condition"
            ],
            "gradient": "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
        }
    }
    
    if cb_type not in info_data:
        raise HTTPException(status_code=404, detail="Color blindness type not found")
    
    return templates.TemplateResponse("info.html", {
        "request": request,
        "cb_type": cb_type,
        "data": info_data[cb_type]
    })

@router.get("/correction/{cb_type}", response_class=HTMLResponse)
async def correction_page(request: Request, cb_type: str):
    """Image correction page"""
    if cb_type not in ["protanopia", "deuteranopia", "tritanopia"]:
        raise HTTPException(status_code=404, detail="Invalid type")
    
    return templates.TemplateResponse("correction.html", {
        "request": request,
        "cb_type": cb_type
    })

@router.post("/api/correct")
async def correct_image(
    file: UploadFile = File(...),
    type: str = Form(...),
    strength: float = Form(1.0)
):
    """API endpoint to correct uploaded image"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        corrected = correction_service.correct_image(image, type, strength)
        
        img_byte_arr = io.BytesIO()
        corrected.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        return StreamingResponse(img_byte_arr, media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/test/submit")
async def submit_test(answers: dict):
    """Submit Ishihara test answers and get results"""
    correct_count = 0
    total = len(ISHIHARA_PLATES)
    
    for plate in ISHIHARA_PLATES:
        user_answer = answers.get(f"plate_{plate['number']}")
        if user_answer == plate['correct']:
            correct_count += 1
    
    score_percentage = (correct_count / total) * 100
    
    if score_percentage >= 80:
        diagnosis = "Normal Color Vision"
        recommended_type = None
    elif score_percentage >= 50:
        diagnosis = "Mild Color Vision Deficiency"
        recommended_type = "deuteranopia"
    else:
        diagnosis = "Significant Color Vision Deficiency"
        recommended_type = "protanopia"
    
    return {
        "score": correct_count,
        "total": total,
        "percentage": score_percentage,
        "diagnosis": diagnosis,
        "recommended_type": recommended_type
    }