from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ApplianceInput(BaseModel):
    name: str = Field(..., description="Appliance name e.g. Fan, Refrigerator, Rice Mill")
    quantity: int = Field(default=1, ge=1, le=100, description="Quantity of appliances")
    hours: float = Field(default=5.0, ge=0.0, le=24.0, description="Operating hours per day")
    watts: Optional[float] = Field(default=None, description="Appliance wattage if customized")

class ExistingSolarInput(BaseModel):
    size: Optional[str] = Field(default=None, description="Solar capacity e.g. '2 kW'")
    monthly_generation: Optional[str] = Field(default=None, description="Monthly generation in units")
    battery: Optional[str] = Field(default=None, description="Battery present: 'Yes' or 'No'")

class AssessmentRequest(BaseModel):
    business: Optional[str] = Field(default="Grocery shop", description="Business type")
    bill: float = Field(default=2400.0, ge=0.0, le=1000000.0, description="Monthly electricity bill in ₹")
    appliances: List[ApplianceInput] = Field(default_factory=list, description="List of appliances selected")
    solar: str = Field(default="no", description="Has solar panels: 'yes' or 'no'")
    existing_solar: Optional[ExistingSolarInput] = None
    roof: str = Field(default="Good roof space", description="Roof space description")
    lang: str = Field(default="en-IN", description="Preferred language: en-IN, te-IN, hi-IN")

class ApplianceBreakdown(BaseModel):
    name: str
    kwh: float
    quantity: int
    hours: float
    watts: float
    percentage: float

class VendorInfo(BaseModel):
    name: str
    price_range: str
    rating: str
    address: str
    phone: str

class SolarSummary(BaseModel):
    status: str
    recommended_kw: float
    min_kw: int
    max_kw: int
    daily_generation_kwh: float
    grid_reduction_percent: int
    engineering_assumptions: Dict[str, Any]
    vendors: List[VendorInfo]

class MLInsights(BaseModel):
    predicted_tariff_per_kwh: float
    efficiency_score: int
    peer_comparison: str
    potential_monthly_savings_rs: float
    ml_notice: str = "ML model provides advisory pattern scoring based on synthetic regional survey data. Energy calculations remain deterministic."

class RecommendationDetail(BaseModel):
    recommendation: str
    reason: str

class AssessmentResponse(BaseModel):
    success: bool = True
    assessment_id: Optional[int] = None
    daily_kwh: float
    monthly_kwh: float
    monthly_bill: float
    derived_effective_tariff: float
    bill_warning: Optional[str] = None
    major_consumer: str
    solar_status: str
    appliance_breakdown: List[ApplianceBreakdown]
    solar_summary: SolarSummary
    ml_insights: MLInsights
    recommendations: List[str]
    recommendation_details: List[RecommendationDetail] = Field(default_factory=list)
    saving_tips: List[str]
    explanation: List[str]

class VoiceProcessRequest(BaseModel):
    transcript: str
    question_type: str = Field(default="general", description="business, bill, equipment, hours, solar, roof, existingSolar")
    lang: str = Field(default="en-IN")

class VoiceProcessResponse(BaseModel):
    success: bool
    question_type: str
    extracted_value: Any
    message: str
