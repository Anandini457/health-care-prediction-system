def get_schedule_recommendation(risk_level: str) -> dict:
    """
    Returns scheduling and overbooking recommendations based on no-show risk level.
    """
    if risk_level == "High":
        return {
            "action": "Overbook Slot",
            "details": "Patient has a high probability of missing the appointment. Recommend double-booking this time slot to maximize resource utilization.",
            "color": "#ef4444" # red
        }
    elif risk_level == "Medium":
        return {
            "action": "Send Reminders",
            "details": "Patient has a moderate risk. Send an automated SMS or phone call reminder 24 hours before the appointment. Do not overbook unless necessary.",
            "color": "#f59e0b" # yellow
        }
    else:
        return {
            "action": "Standard Booking",
            "details": "Patient is highly likely to attend. Maintain standard booking. Do not overbook.",
            "color": "#10b981" # green
        }
