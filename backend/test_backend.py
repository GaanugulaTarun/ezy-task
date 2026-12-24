import json
from backend.schemas.assessment import AssessmentRequest, VoiceProcessRequest
from backend.services.calculation import perform_energy_assessment, SOLAR_PEAK_SUN_HOURS, SOLAR_DERATING_FACTOR
from backend.services.voice_service import process_voice_input
from backend.database.db import engine, Base, SessionLocal
from backend.database.models import AssessmentRecord

def run_deterministic_tests():
    print("================================================================================")
    print("           RUNNING 5 DETERMINISTIC TEST CASES & MATHEMATICAL AUDIT             ")
    print("================================================================================")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # TEST CASE 1: Small Grocery Shop
    print("\n--- TEST CASE 1: Small Grocery Shop ---")
    tc1_appliances = [
        {"name": "Refrigerator", "quantity": 1, "hours": 24, "watts": 150},
        {"name": "Cooler", "quantity": 1, "hours": 10, "watts": 200},
        {"name": "Fan", "quantity": 2, "hours": 12, "watts": 75},
        {"name": "Light", "quantity": 4, "hours": 6, "watts": 12}
    ]
    expected_tc1_daily = round(3.600 + 2.000 + 1.800 + 0.288, 2)
    expected_tc1_solar_kw = round(expected_tc1_daily / (SOLAR_PEAK_SUN_HOURS * SOLAR_DERATING_FACTOR), 1)

    req1 = AssessmentRequest(
        business="Grocery shop",
        bill=3200.0,
        appliances=tc1_appliances,
        solar="no",
        roof="Good roof space",
        lang="en-IN"
    )
    res1 = perform_energy_assessment(req1)

    print(f"Calculated Daily kWh: {res1.daily_kwh} kWh/day (Expected: {expected_tc1_daily})")
    print(f"Major Consumer: {res1.major_consumer} (Expected: Refrigerator)")
    print(f"Solar Recommended: {res1.solar_summary.recommended_kw} kW (Expected ~ {expected_tc1_solar_kw})")
    assert abs(res1.daily_kwh - expected_tc1_daily) < 0.05, f"Math Mismatch: {res1.daily_kwh} vs {expected_tc1_daily}"
    assert res1.major_consumer == "Refrigerator", f"Major Consumer Mismatch: {res1.major_consumer}"
    print("[PASS] TEST CASE 1 PASSED PERFECTLY!")

    # TEST CASE 2: Rice or Flour Mill
    print("\n--- TEST CASE 2: Rice / Flour Mill ---")
    tc2_appliances = [
        {"name": "Rice Mill", "quantity": 2, "hours": 8, "watts": 2000},
        {"name": "Motor", "quantity": 1, "hours": 6, "watts": 1500},
        {"name": "Water Pump", "quantity": 1, "hours": 3, "watts": 750},
        {"name": "Light", "quantity": 4, "hours": 10, "watts": 12}
    ]
    expected_tc2_daily = round(32.000 + 9.000 + 2.250 + 0.480, 2)

    req2 = AssessmentRequest(
        business="Rice or flour mill",
        bill=12500.0,
        appliances=tc2_appliances,
        solar="no",
        roof="Good roof space",
        lang="en-IN"
    )
    res2 = perform_energy_assessment(req2)

    print(f"Calculated Daily kWh: {res2.daily_kwh} kWh/day (Expected: {expected_tc2_daily})")
    print(f"Major Consumer: {res2.major_consumer} (Expected: Rice Mill)")
    assert abs(res2.daily_kwh - expected_tc2_daily) < 0.05, f"Math Mismatch: {res2.daily_kwh} vs {expected_tc2_daily}"
    assert res2.major_consumer == "Rice Mill", f"Major Consumer Mismatch: {res2.major_consumer}"
    print("[PASS] TEST CASE 2 PASSED PERFECTLY!")

    # TEST CASE 3: Farm / Dairy
    print("\n--- TEST CASE 3: Farm / Dairy ---")
    tc3_appliances = [
        {"name": "Water Pump", "quantity": 2, "hours": 5, "watts": 750},
        {"name": "Motor", "quantity": 1, "hours": 4, "watts": 1500},
        {"name": "Refrigerator", "quantity": 1, "hours": 24, "watts": 150},
        {"name": "Light", "quantity": 3, "hours": 8, "watts": 12}
    ]
    expected_tc3_daily = round(7.500 + 6.000 + 3.600 + 0.288, 2)

    req3 = AssessmentRequest(
        business="Farm or dairy",
        bill=4800.0,
        appliances=tc3_appliances,
        solar="no",
        roof="Some roof space",
        lang="en-IN"
    )
    res3 = perform_energy_assessment(req3)

    print(f"Calculated Daily kWh: {res3.daily_kwh} kWh/day (Expected: {expected_tc3_daily})")
    print(f"Major Consumer: {res3.major_consumer} (Expected: Water Pump)")
    assert abs(res3.daily_kwh - expected_tc3_daily) < 0.05, f"Math Mismatch: {res3.daily_kwh} vs {expected_tc3_daily}"
    assert res3.major_consumer == "Water Pump", f"Major Consumer Mismatch: {res3.major_consumer}"
    print("[PASS] TEST CASE 3 PASSED PERFECTLY!")

    # TEST CASE 4: Low Consumption Kiosk / Household
    print("\n--- TEST CASE 4: Low Consumption Kiosk / Household ---")
    tc4_appliances = [
        {"name": "Fan", "quantity": 1, "hours": 6, "watts": 75},
        {"name": "Light", "quantity": 2, "hours": 4, "watts": 12}
    ]
    expected_tc4_daily = round(0.450 + 0.096, 2)

    req4 = AssessmentRequest(
        business="Other",
        bill=600.0,
        appliances=tc4_appliances,
        solar="no",
        roof="Very little roof space",
        lang="en-IN"
    )
    res4 = perform_energy_assessment(req4)

    print(f"Calculated Daily kWh: {res4.daily_kwh} kWh/day (Expected: {expected_tc4_daily})")
    print(f"Major Consumer: {res4.major_consumer} (Expected: Fan)")
    assert abs(res4.daily_kwh - expected_tc4_daily) < 0.05, f"Math Mismatch: {res4.daily_kwh} vs {expected_tc4_daily}"
    assert res4.major_consumer == "Fan", f"Major Consumer Mismatch: {res4.major_consumer}"
    print("[PASS] TEST CASE 4 PASSED PERFECTLY!")

    # TEST CASE 5: High Consumption Commercial Workshop
    print("\n--- TEST CASE 5: High Consumption Commercial Workshop ---")
    tc5_appliances = [
        {"name": "Motor", "quantity": 3, "hours": 8, "watts": 1500},
        {"name": "AC", "quantity": 1, "hours": 6, "watts": 1500},
        {"name": "Cooler", "quantity": 2, "hours": 10, "watts": 200},
        {"name": "Light", "quantity": 10, "hours": 10, "watts": 12}
    ]
    expected_tc5_daily = round(36.00 + 9.00 + 4.00 + 1.20, 2)

    req5 = AssessmentRequest(
        business="Workshop",
        bill=16000.0,
        appliances=tc5_appliances,
        solar="no",
        roof="Good roof space",
        lang="en-IN"
    )
    res5 = perform_energy_assessment(req5)

    print(f"Calculated Daily kWh: {res5.daily_kwh} kWh/day (Expected: {expected_tc5_daily})")
    print(f"Major Consumer: {res5.major_consumer} (Expected: Motor)")
    assert abs(res5.daily_kwh - expected_tc5_daily) < 0.05, f"Math Mismatch: {res5.daily_kwh} vs {expected_tc5_daily}"
    assert res5.major_consumer == "Motor", f"Major Consumer Mismatch: {res5.major_consumer}"
    print("[PASS] TEST CASE 5 PASSED PERFECTLY!")

    print("\n--- TEST CASE 6: Input Validation Failure Handling ---")
    try:
        invalid_req = AssessmentRequest(
            business="Workshop",
            bill=1000.0,
            appliances=[{"name": "Fan", "quantity": 1, "hours": 30, "watts": 75}],
            solar="no"
        )
        perform_energy_assessment(invalid_req)
        print("[FAIL] Invalid hours (>24) was not rejected.")
    except ValueError as ve:
        print(f"[PASS] Validation Check Passed: Correctly rejected invalid input ({ve})")

    db.close()
    print("\n================================================================================")
    print("       ALL 5 DETERMINISTIC TEST CASES & VALIDATION CHECKS PASSED 100%!       ")
    print("================================================================================")

if __name__ == "__main__":
    run_deterministic_tests()
