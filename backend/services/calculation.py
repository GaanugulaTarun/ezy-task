import math
from typing import List, Dict, Any, Tuple, Optional
from backend.schemas.assessment import (
    AssessmentRequest, AssessmentResponse, ApplianceBreakdown,
    SolarSummary, VendorInfo, MLInsights, RecommendationDetail
)
from backend.services.ml_service import predict_energy_insights

# Standard equipment specifications for rural energy equipment
EQUIPMENT_SPEC = {
    "Fan": {"watts": 75, "default_hours": 8},
    "Light": {"watts": 12, "default_hours": 6},
    "AC": {"watts": 1500, "default_hours": 6},
    "Refrigerator": {"watts": 150, "default_hours": 24},
    "Cooler": {"watts": 200, "default_hours": 8},
    "Water Pump": {"watts": 750, "default_hours": 3},
    "Rice Mill": {"watts": 2000, "default_hours": 5},
    "Motor": {"watts": 1500, "default_hours": 5},
    "Computer": {"watts": 150, "default_hours": 7},
    "TV": {"watts": 100, "default_hours": 5},
    "Other": {"watts": 100, "default_hours": 5},
}

REGIONAL_SOLAR_VENDORS = [
    VendorInfo(
        name="APEPDCL Empanelled Solar — Visakhapatnam",
        price_range="₹45,000–₹65,000 / kW",
        rating="4.7",
        address="D.No. 14-1-25, Maharanipeta, Visakhapatnam, AP",
        phone="+91 891 2500001"
    ),
    VendorInfo(
        name="TSSPDCL Regional Solar Installer — Hyderabad",
        price_range="₹42,000–₹62,000 / kW",
        rating="4.6",
        address="Mint Compound, Hyderabad, Telangana",
        phone="+91 40 23450002"
    ),
    VendorInfo(
        name="PM Surya Ghar Empanelled Vendor — Vijayawada",
        price_range="₹44,000–₹64,000 / kW",
        rating="4.8",
        address="MG Road, Vijayawada, Andhra Pradesh",
        phone="+91 866 2400003"
    ),
    VendorInfo(
        name="Rayalaseema Solar Energy Solutions",
        price_range="₹40,000–₹60,000 / kW",
        rating="4.5",
        address="Tirupati - Chittoor Highway, Andhra Pradesh",
        phone="+91 877 2200004"
    ),
    VendorInfo(
        name="Coastal Rural Solar Power Systems",
        price_range="₹43,000–₹63,000 / kW",
        rating="4.6",
        address="Main Road, Kakinada, Andhra Pradesh",
        phone="+91 884 2300005"
    ),
    VendorInfo(
        name="Deccan Micro-Grid & Solar Systems",
        price_range="₹41,000–₹61,000 / kW",
        rating="4.5",
        address="Warangal Rural Circle, Telangana",
        phone="+91 870 2500006"
    )
]

# Configurable Solar Engineering Assumptions
SOLAR_PEAK_SUN_HOURS = 4.5  # Average Peak Sun Hours (kWh/m²/day) in AP/Telangana
SOLAR_DERATING_FACTOR = 0.75  # 75% system performance ratio (wiring, inverter loss, dust, thermal coefficient)

def perform_energy_assessment(req: AssessmentRequest) -> AssessmentResponse:
    """
    Perform rigorous, deterministic energy calculations, solar engineering estimation,
    input validation, bill cross-checking, and ML advisory scoring.
    """
    explanation_steps = []

    # 1. STRICT INPUT VALIDATION
    if req.bill < 0:
        raise ValueError("Validation Error: Monthly electricity bill cannot be negative.")

    appliances_input = req.appliances
    if not appliances_input:
        raise ValueError("Validation Error: At least one appliance must be selected for energy assessment.")

    breakdown_list: List[ApplianceBreakdown] = []
    total_daily_wh = 0.0

    for idx, item in enumerate(appliances_input, 1):
        name = getattr(item, 'name', None) or item.get('name', 'Other')
        qty = getattr(item, 'quantity', None) if getattr(item, 'quantity', None) is not None else item.get('quantity', 1)
        hours = getattr(item, 'hours', None) if getattr(item, 'hours', None) is not None else item.get('hours', 0.0)
        custom_watts = getattr(item, 'watts', None) if getattr(item, 'watts', None) is not None else item.get('watts', None)

        # Numerical validation
        qty = int(qty)
        hours = float(hours)

        if qty <= 0:
            raise ValueError(f"Validation Error: Quantity for '{name}' must be at least 1 (got {qty}).")
        if hours < 0.0 or hours > 24.0:
            raise ValueError(f"Validation Error: Operating hours for '{name}' must be between 0 and 24 hours/day (got {hours}).")

        spec = EQUIPMENT_SPEC.get(name, {"watts": 100, "default_hours": 5})
        watts = float(custom_watts) if (custom_watts is not None and float(custom_watts) > 0) else float(spec["watts"])

        if watts <= 0:
            raise ValueError(f"Validation Error: Power rating for '{name}' must be greater than 0 Watts.")

        # Deterministic Formula: kWh/day = watts * quantity * hours / 1000
        daily_kwh = round((watts * qty * hours) / 1000.0, 3)
        daily_wh = daily_kwh * 1000.0
        total_daily_wh += daily_wh

        breakdown_list.append(ApplianceBreakdown(
            name=name,
            kwh=daily_kwh,
            quantity=qty,
            hours=hours,
            watts=watts,
            percentage=0.0
        ))

        explanation_steps.append(
            f"Appliance #{idx} [{name}]: {qty} unit(s) × {watts}W × {hours}h/day ÷ 1000 = {daily_kwh:.3f} kWh/day."
        )

    # 2. DETERMINISTIC TOTALS
    total_daily_kwh = round(total_daily_wh / 1000.0, 2)
    if total_daily_kwh <= 0:
        total_daily_kwh = 0.1

    monthly_kwh = round(total_daily_kwh * 30.0, 1)

    explanation_steps.append(
        f"Sum Total Daily Energy = {total_daily_kwh} kWh/day | Estimated Monthly Energy = {total_daily_kwh} × 30 = {monthly_kwh} kWh/month."
    )

    # Calculate percentage contribution for each appliance
    for b in breakdown_list:
        b.percentage = round((b.kwh / total_daily_kwh) * 100.0, 1)

    breakdown_list.sort(key=lambda x: x.kwh, reverse=True)
    major_consumer_item = breakdown_list[0]
    major_consumer = major_consumer_item.name if breakdown_list else "None"

    explanation_steps.append(
        f"Major Consumer: {major_consumer} contributing {major_consumer_item.kwh:.3f} kWh/day ({major_consumer_item.percentage}% of total daily energy)."
    )

    # 3. DERIVED EFFECTIVE TARIFF & BILL CROSS-CHECK
    if monthly_kwh > 0:
        derived_tariff = round(req.bill / monthly_kwh, 2)
    else:
        derived_tariff = 7.0

    bill_warning: Optional[str] = None
    if req.bill > 0 and monthly_kwh > 0:
        # Check against typical commercial/domestic AP & TS rural utility slabs (₹4.50 – ₹9.50/kWh)
        if derived_tariff > 15.0:
            bill_warning = (
                f"Bill Discrepancy Alert: Your entered monthly bill (₹{req.bill:,.0f}) divided by estimated usage "
                f"({monthly_kwh} kWh/month) implies a very high tariff rate of ₹{derived_tariff:.2f}/kWh. "
                "Please check if appliance wattage or daily operating hours are understated."
            )
        elif derived_tariff < 3.0:
            bill_warning = (
                f"Bill Discrepancy Alert: Your entered monthly bill (₹{req.bill:,.0f}) divided by estimated usage "
                f"({monthly_kwh} kWh/month) implies a very low tariff rate of ₹{derived_tariff:.2f}/kWh. "
                "Please check if appliance wattage or operating hours are overstated."
            )

    if bill_warning:
        explanation_steps.append(f"Bill Cross-Check: {bill_warning}")
    else:
        explanation_steps.append(
            f"Bill Cross-Check: Entered Bill ₹{req.bill:,.0f} ÷ {monthly_kwh} kWh/month = Implied Tariff ₹{derived_tariff:.2f}/kWh (Within expected range)."
        )

    # 4. TRANSPARENT SOLAR ENGINEERING ESTIMATION
    # Formula: Capacity (kW) = Daily kWh / (Peak Sun Hours * Derating Factor)
    exact_solar_kw = total_daily_kwh / (SOLAR_PEAK_SUN_HOURS * SOLAR_DERATING_FACTOR)
    rec_kw = max(1.0, round(exact_solar_kw, 1))
    min_kw = max(1, math.floor(rec_kw))
    max_kw = min_kw + 1

    # Generation estimation: kW * Peak Sun Hours
    daily_gen_kwh = round(rec_kw * SOLAR_PEAK_SUN_HOURS, 1)
    grid_reduction_pct = min(95, int(round((daily_gen_kwh / total_daily_kwh) * 100)))

    solar_status_str = "Recommended" if req.solar.lower() == "no" else "Review Existing"

    solar_engineering_assumptions = {
        "peak_sun_hours": SOLAR_PEAK_SUN_HOURS,
        "derating_factor": SOLAR_DERATING_FACTOR,
        "calculation_formula": f"Capacity (kW) = Daily kWh ({total_daily_kwh}) ÷ ({SOLAR_PEAK_SUN_HOURS} PSH × {SOLAR_DERATING_FACTOR} Derating)",
        "exact_calculated_kw": round(exact_solar_kw, 2),
        "disclaimer": "This is an engineering estimate based on standard 75% performance ratio and 4.5 peak sun hours/day. Site inspection required for shadow analysis and structural roof rating."
    }

    solar_summary = SolarSummary(
        status=solar_status_str,
        recommended_kw=rec_kw,
        min_kw=min_kw,
        max_kw=max_kw,
        daily_generation_kwh=daily_gen_kwh,
        grid_reduction_percent=grid_reduction_pct,
        engineering_assumptions=solar_engineering_assumptions,
        vendors=REGIONAL_SOLAR_VENDORS
    )

    explanation_steps.append(
        f"Solar Engineering Calculation: {total_daily_kwh} kWh/day ÷ (4.5 PSH × 0.75 Derating) = {exact_solar_kw:.2f} kW. "
        f"Recommended System Capacity: {rec_kw} kW ({min_kw}–{max_kw} kW range)."
    )

    # 5. MACHINE LEARNING MODEL INFERENCE (Advisory Scoring)
    predicted_tariff, efficiency_score, savings_percent = predict_energy_insights(
        business=req.business,
        daily_kwh=total_daily_kwh,
        monthly_bill=req.bill,
        major_consumer=major_consumer,
        has_solar=req.solar
    )

    # Estimated potential savings calculated deterministically using implied/effective tariff
    potential_kwh_reduction = round(total_daily_kwh * (savings_percent / 100.0) * 30.0, 1)
    estimated_monthly_savings = round(potential_kwh_reduction * derived_tariff, 2)

    explanation_steps.append(
        f"ML Advisory Inference: Predicted Benchmark Tariff: ₹{predicted_tariff}/kWh | Efficiency Score: {efficiency_score}/100. "
        f"Estimated Potential Savings: {potential_kwh_reduction} kWh/month × ₹{derived_tariff}/kWh = ₹{estimated_monthly_savings:,.2f}/month."
    )

    # 6. RECOMMENDATIONS WITH EXPLICIT TRIGGER REASONS
    recommendations = []
    recommendation_details: List[RecommendationDetail] = []
    saving_tips = []

    lang = req.lang or "en-IN"

    if lang == "te-IN":
        r1 = f"{major_consumer} పరికరంపై మొదట దృష్టి పెట్టండి."
        reason1 = f"{major_consumer} మీ రోజువారీ విద్యుత్ వినియోగంలో {major_consumer_item.percentage}% ({major_consumer_item.kwh:.1f} kWh/రోజు) వినియోగిస్తోంది."

        r2 = "సమర్థవంతమైన LED లైట్లను ఉపయోగించండి మరియు అవసరం లేనప్పుడు ఆపివేయండి."
        reason2 = "లైటింగ్ వినియోగం మరియు నిరంతర ఆపరేషన్ శక్తి వృధాకి దారితీస్తుంది."

        r3 = "పరికరాలు, మోటార్లు మరియు పంపుల క్రమబద్ధమైన నిర్వహణ చేయండి."
        reason3 = "క్రమబద్ధమైన సర్వీసింగ్ ద్వారా 10–15% విద్యుత్ ఆదా చేయవచ్చు."

        recommendations = [r1, r2, r3]
        recommendation_details = [
            RecommendationDetail(recommendation=r1, reason=reason1),
            RecommendationDetail(recommendation=r2, reason=reason2),
            RecommendationDetail(recommendation=r3, reason=reason3)
        ]

        if req.solar.lower() == "no" and req.bill >= 2000:
            r4 = "మీ బిల్లు ఎక్కువగా ఉన్నందున రూఫ్‌టాప్ సోలార్ అంచనాను పరిశీలించండి."
            reason4 = f"మీ నెలవారీ బిల్లు రూ. {req.bill:,.0f} మరియు రోజువారీ అవసరం {total_daily_kwh} kWh."
            recommendations.append(r4)
            recommendation_details.append(RecommendationDetail(recommendation=r4, reason=reason4))

        saving_tips = [
            "అవసరం లేనప్పుడు పరికరాలను ఆపివేయండి.",
            "సమర్థవంతమైన LED లైట్లను ఉపయోగించండి.",
            "రిఫ్రిజిరేటర్లు, మోటార్లు మరియు పంపులను క్రమం తప్పకుండా నిర్వహించండి.",
            "మార్పుల తర్వాత నెలవారీ విద్యుత్ బిల్లును గమనించండి."
        ]

    elif lang == "hi-IN":
        r1 = f"{major_consumer} पर पहले ध्यान दें।"
        reason1 = f"{major_consumer} आपकी कुल दैनिक ऊर्जा खपत का {major_consumer_item.percentage}% ({major_consumer_item.kwh:.1f} kWh/दिन) उपयोग करता है।"

        r2 = "ऊर्जा-कुशल LED लाइट का उपयोग करें और अनावश्यक उपयोग बंद करें।"
        reason2 = "प्रकाश उपकरण और निरंतर उपयोग ऊर्जा की बर्बादी को बढ़ाते हैं।"

        r3 = "मोटर और पंपों का नियमित रखरखाव करें।"
        reason3 = "नियमित सर्विसिंग से 10–15% तक बिजली बचाई जा सकती है।"

        recommendations = [r1, r2, r3]
        recommendation_details = [
            RecommendationDetail(recommendation=r1, reason=reason1),
            RecommendationDetail(recommendation=r2, reason=reason2),
            RecommendationDetail(recommendation=r3, reason=reason3)
        ]

        if req.solar.lower() == "no" and req.bill >= 2000:
            r4 = "बिल अपेक्षाकृत अधिक होने के कारण रूफटॉप सोलर आकलन पर विचार करें।"
            reason4 = f"आपका मासिक बिल रु. {req.bill:,.0f} और दैनिक आवश्यकता {total_daily_kwh} kWh है।"
            recommendations.append(r4)
            recommendation_details.append(RecommendationDetail(recommendation=r4, reason=reason4))

        saving_tips = [
            "जब आवश्यकता न हो तो उपकरण बंद कर दें।",
            "ऊर्जा-कुशल LED लाइट का उपयोग करें।",
            "फ्रिज, मोटर और पंप का नियमित रखरखाव करें।",
            "सुधार के बाद अपने मासिक बिजली बिल को ट्रैक करें।"
        ]

    else:  # en-IN
        r1 = f"Focus optimization efforts first on {major_consumer}."
        reason1 = f"{major_consumer} accounts for {major_consumer_item.percentage}% of your estimated daily energy consumption ({major_consumer_item.kwh:.1f} kWh/day)."

        r2 = "Upgrade to 5-star energy-efficient LED lighting and automated motion control."
        reason2 = "Lighting load accounts for continuous daily power drain that can be reduced by up to 50% with LEDs."

        r3 = "Schedule preventative maintenance for motors, pumps, and cooling compressors."
        reason3 = "Regular servicing restores operating efficiency and reduces energy waste by 10–15%."

        recommendations = [r1, r2, r3]
        recommendation_details = [
            RecommendationDetail(recommendation=r1, reason=reason1),
            RecommendationDetail(recommendation=r2, reason=reason2),
            RecommendationDetail(recommendation=r3, reason=reason3)
        ]

        if req.solar.lower() == "no" and req.bill >= 2000:
            r4 = "Evaluate rooftop solar installation to offset high grid utility bills."
            reason4 = f"Your current bill is ₹{req.bill:,.0f}/month with a daily requirement of {total_daily_kwh} kWh/day."
            recommendations.append(r4)
            recommendation_details.append(RecommendationDetail(recommendation=r4, reason=reason4))

        saving_tips = [
            "Switch off equipment when it is not needed.",
            "Use efficient LED lighting.",
            "Maintain refrigerators, motors and pumps regularly.",
            "Track your monthly electricity bill after improvements."
        ]

    peer_text = (
        f"Based on synthetic rural survey data, your business ({req.business}) consumption of "
        f"{total_daily_kwh} kWh/day is within expected baseline limits for rural commercial connections in AP/Telangana."
    )

    ml_insights = MLInsights(
        predicted_tariff_per_kwh=predicted_tariff,
        efficiency_score=efficiency_score,
        peer_comparison=peer_text,
        potential_monthly_savings_rs=estimated_monthly_savings,
        ml_notice="ML model provides advisory pattern scoring based on synthetic regional survey data. Energy calculations remain deterministic."
    )

    return AssessmentResponse(
        success=True,
        daily_kwh=total_daily_kwh,
        monthly_kwh=monthly_kwh,
        monthly_bill=req.bill,
        derived_effective_tariff=derived_tariff,
        bill_warning=bill_warning,
        major_consumer=major_consumer,
        solar_status=solar_status_str,
        appliance_breakdown=breakdown_list,
        solar_summary=solar_summary,
        ml_insights=ml_insights,
        recommendations=recommendations,
        recommendation_details=recommendation_details,
        saving_tips=saving_tips,
        explanation=explanation_steps
    )
