import datetime
from sqlalchemy import Column, Integer, Float, String, Text, DateTime
from backend.database.db import Base

class AssessmentRecord(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    business_type = Column(String(100), index=True)
    monthly_bill = Column(Float)
    daily_kwh = Column(Float)
    major_consumer = Column(String(100))
    solar_status = Column(String(50))
    roof_space = Column(String(100))
    recommended_solar_kw = Column(Float)
    estimated_savings_rs = Column(Float)
    language = Column(String(10), default="en-IN")
    raw_input_json = Column(Text)
    result_json = Column(Text)

class SolarVendorRecord(Base):
    __tablename__ = "solar_vendors"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200))
    price_range = Column(String(100))
    rating = Column(String(20))
    address = Column(String(300))
    phone = Column(String(50))
    region = Column(String(100), default="Andhra Pradesh")
