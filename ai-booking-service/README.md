# 🚗 AutoService AI — Vehicle Booking Chatbot

An AI-powered vehicle service booking chatbot built with Streamlit and Claude AI. Customers can book, enquire, cancel, or reschedule vehicle services through a conversational interface.

## Prerequisites

- Python 3.10+
- pip
- An Anthropic API key ([get one here](https://console.anthropic.com/))

## Setup Instructions

```bash
# 1. Clone and navigate to the project
cd ai-booking-service

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 4. Run the app
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## How the 4 Booking Flows Work

### 1. Book a Service
- Click "📅 Book a Service" or type your request
- ServiceBot shows available vehicles
- You choose a vehicle and service type
- Provide your name, phone, and preferred date
- Receive a booking confirmation with a reference ID (e.g., `BK-20250516-0042`)

### 2. Enquire on a Booking
- Click "🔍 Enquire on a Booking" or type your request
- Provide your booking ID or vehicle registration
- ServiceBot returns full booking details

### 3. Cancel a Booking
- Click "❌ Cancel a Booking" or type your request
- Provide your booking ID
- Optionally give a cancellation reason
- ServiceBot confirms cancellation and frees the vehicle slot

### 4. Reschedule a Booking
- Click "🔄 Reschedule a Booking" or type your request
- Provide your booking ID and new preferred date/time
- ServiceBot confirms the updated schedule

## Updating Vehicle Data

1. Edit `data/vehicles.xlsx` with your vehicle information
2. Click the **"🔄 Refresh Vehicle Data"** button in the sidebar
3. The AI immediately uses the updated vehicle list — no restart needed

## File Structure

```
ai-booking-service/
├── app.py                  # Main Streamlit app & chat UI
├── backend/
│   ├── __init__.py
│   ├── ai_agent.py         # Claude AI integration & system prompt
│   ├── booking_manager.py  # Booking CRUD operations
│   ├── vehicle_loader.py   # Excel reader & vehicle data management
│   └── data_store.py       # JSON-based booking persistence
├── data/
│   ├── vehicles.xlsx       # Vehicle details (auto-generated on first run)
│   └── bookings.json       # Persisted bookings (auto-created)
├── .env                    # Your API key (not committed to git)
├── .env.example            # Template for .env
├── requirements.txt
└── README.md
```

## Notes

- Bookings are persisted to `data/bookings.json` and survive page refreshes
- Vehicle availability updates automatically when bookings are created or cancelled
- No authentication is required — this is a demo/MVP application
- The AI always has the latest vehicle and booking data injected into every conversation turn
