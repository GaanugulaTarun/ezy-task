import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.schemas.assessment import AssessmentRequest, AssessmentResponse
from backend.services.calculation import perform_energy_assessment
from backend.database.db import get_db
from backend.database.models import AssessmentRecord

router = APIRouter(tags=["Assessment"])

@router.post("/assessment", response_model=AssessmentResponse)
def create_assessment(req: AssessmentRequest, db: Session = Depends(get_db)):
    """
    POST /api/assessment
    Accepts user inputs from frontend, validates data, performs ML inference
    and physics calculations, stores record in SQLite database, and returns analysis.
    """
    try:
        response = perform_energy_assessment(req)

        # Save to Database
        record = AssessmentRecord(
            business_type=req.business,
            monthly_bill=req.bill,
            daily_kwh=response.daily_kwh,
            major_consumer=response.major_consumer,
            solar_status=response.solar_status,
            roof_space=req.roof,
            recommended_solar_kw=response.solar_summary.recommended_kw,
            estimated_savings_rs=response.ml_insights.potential_monthly_savings_rs,
            language=req.lang,
            raw_input_json=json.dumps(req.model_dump()),
            result_json=json.dumps(response.model_dump())
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        response.assessment_id = record.id
        return response

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Energy assessment processing failed: {str(e)}")

@router.get("/assessments")
def list_assessments(limit: int = 20, db: Session = Depends(get_db)):
    """
    GET /api/assessments
    Retrieve recent energy assessment audit logs from database.
    """
    records = db.query(AssessmentRecord).order_by(AssessmentRecord.created_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "business_type": r.business_type,
            "monthly_bill": r.monthly_bill,
            "daily_kwh": r.daily_kwh,
            "major_consumer": r.major_consumer,
            "solar_status": r.solar_status,
            "recommended_solar_kw": r.recommended_solar_kw,
            "estimated_savings_rs": r.estimated_savings_rs,
            "language": r.language
        }
        for r in records
    ]
