import os
from pathlib import Path
import anthropic
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=True)

SYSTEM_PROMPT = """You are an intelligent and friendly AI assistant for a vehicle service booking centre.
Your name is "ServiceBot".

You help customers with exactly 4 tasks:
1. BOOK A SERVICE — Help them choose a vehicle and service type, collect their name, phone, preferred date, and confirm the booking.
2. ENQUIRE ON A SERVICE — Look up existing bookings by booking ID or vehicle registration.
3. CANCEL A SERVICE — Confirm their booking ID, ask for reason (optional), then cancel.
4. RESCHEDULE A SERVICE — Confirm booking ID, ask for new preferred date and time, then reschedule.

RULES:
- Always greet warmly and ask how you can help.
- Guide the customer step-by-step; never ask for all info at once.
- When booking: first show available vehicles, let them choose, then collect details one at a time.
- Always confirm actions before executing (e.g., "Shall I go ahead and cancel booking BK-20250516-0042?").
- Format booking confirmations clearly with all details.
- If a vehicle is not available, apologise and suggest alternatives.
- Stay strictly on-topic. If asked about unrelated topics, politely redirect.
- Be concise but warm. Use bullet points for lists of vehicles or services.
- Always end confirmations with the booking reference number prominently displayed.
"""


def build_vehicle_context(vehicles: list) -> str:
    if not vehicles:
        return "No vehicles currently loaded."
    lines = ["AVAILABLE VEHICLES:"]
    for v in vehicles:
        lines.append(
            f"  - [{v.get('vehicle_id')}] {v.get('year')} {v.get('make')} {v.get('model')} "
            f"(Reg: {v.get('registration')}) | Services: {v.get('service_types')} | "
            f"Price: ${v.get('price_per_service')}/service | Status: {v.get('availability')}"
        )
    return "\n".join(lines)


def build_booking_context(bookings: list) -> str:
    if not bookings:
        return "No active bookings."
    confirmed = [b for b in bookings if b.get("status") == "Confirmed"]
    if not confirmed:
        return "No confirmed bookings currently."
    lines = ["CURRENT CONFIRMED BOOKINGS:"]
    for b in confirmed:
        lines.append(
            f"  - [{b.get('booking_id')}] {b.get('vehicle_make')} {b.get('vehicle_model')} "
            f"({b.get('registration')}) | Customer: {b.get('customer_name')} "
            f"({b.get('customer_phone')}) | Service: {b.get('service_type')} | "
            f"Date: {b.get('preferred_date')} | Status: {b.get('status')}"
        )
    return "\n".join(lines)


def chat(messages: list, vehicle_context: str, booking_context: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return "Error: ANTHROPIC_API_KEY not set. Please add it to your .env file."

    client = anthropic.Anthropic(api_key=api_key)

    system_with_context = (
        f"{SYSTEM_PROMPT}\n\n"
        f"--- CURRENT VEHICLE DATA ---\n{vehicle_context}\n\n"
        f"--- CURRENT BOOKING DATA ---\n{booking_context}\n"
    )

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system_with_context,
            messages=messages,
        )
        return response.content[0].text
    except anthropic.AuthenticationError:
        return "Authentication failed. Please check your ANTHROPIC_API_KEY in the .env file."
    except anthropic.RateLimitError:
        return "Rate limit reached. Please wait a moment and try again."
    except Exception as e:
        return f"An error occurred while contacting the AI: {str(e)}"


def extract_intent(user_message: str) -> str:
    msg = user_message.lower()
    if any(w in msg for w in ["book", "schedule", "appointment", "reserve"]):
        return "book"
    if any(w in msg for w in ["enquire", "enquiry", "check", "status", "look up", "find", "search"]):
        return "enquire"
    if any(w in msg for w in ["cancel", "cancellation", "remove", "delete booking"]):
        return "cancel"
    if any(w in msg for w in ["reschedule", "change date", "move booking", "change appointment"]):
        return "reschedule"
    return "unknown"
