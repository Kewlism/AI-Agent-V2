"""
Backend: Agentic Travel Planning System
Orchestrates ResearchAgent, PlanningAgent, BudgetAgent, and BookingAgent
"""

from dotenv import load_dotenv
from trip_context import TripContext
from agents import ResearchAgent, PlanningAgent, BudgetAgent, BookingAgent

load_dotenv()


def generate_trip_plan(destination: str, duration: str, travelers: str, experience: str):
    """
    Main orchestration function: Coordinates all agents to create a complete trip plan.
    
    Flow:
    1. Create TripContext (shared state)
    2. ResearchAgent: Find destination-specific attractions, restaurants, hidden gems
    3. PlanningAgent: Create day-wise itinerary from research
    4. BudgetAgent: Assign costs based on experience level
    5. BookingAgent: Generate booking confirmations
    
    Returns: Complete trip data in format expected by frontend
    """
    print(f"\n✈️ PLANNING: {destination} ({duration} days, {travelers} ppl, {experience})")
    
    try:
        # Convert duration to int
        duration_int = int(duration) if isinstance(duration, str) else duration
        
        # Step 1: Initialize TripContext (shared state for all agents)
        context = TripContext(
            destination=destination,
            duration=duration_int,
            travelers=travelers,
            experience=experience
        )
        
        # Generate trip title
        context.trip_title = f"{experience} {destination} Adventure"
        
        # Step 2: ResearchAgent - Discover destination-specific information
        print("🔍 ResearchAgent: Scanning destination...")
        research_agent = ResearchAgent()
        research_result = research_agent.research(context)
        
        # Step 3: PlanningAgent - Create day-wise itinerary
        print("📅 PlanningAgent: Creating itinerary...")
        planning_agent = PlanningAgent()
        planning_result = planning_agent.plan(context)
        
        # Step 4: BudgetAgent - Assign costs
        print("💰 BudgetAgent: Calculating costs...")
        budget_agent = BudgetAgent()
        budget_result = budget_agent.assign_costs(context)
        
        # Step 5: BookingAgent - Generate bookings
        print("🏨 BookingAgent: Securing bookings...")
        booking_agent = BookingAgent()
        booking_result = booking_agent.book(context)
        
        # Convert context to frontend-expected format
        context_dict = context.to_dict()
        
        # Format response for frontend
        response = {
            "trip_title": context_dict['trip_title'],
            "trip_details": {
                "duration": str(context_dict['duration']),
                "travelers": context_dict['travelers'],
                "experience": context_dict['experience'],
            },
            "budget_data": {
                "total": context_dict['budget']['total'],
                "spent": context_dict['budget']['spent'],
                "remaining": context_dict['budget']['remaining'],
                "breakdown": context_dict['budget']['breakdown'],
                "status": _generate_budget_status(context_dict['budget']),
            },
            "research_agent": {
                "stats": {
                    "attractions": research_result['stats']['attractions'],
                    "restaurants": research_result['stats']['restaurants'],
                    "hidden_gems": research_result['stats']['hidden_gems'],
                },
                "logs": research_result['logs'],
                "research_data": {
                    "cities": [
                        {"name": c.get('name', '') if isinstance(c, dict) else str(c),
                         "description": c.get('description', '') if isinstance(c, dict) else '',
                         "highlights": c.get('highlights', []) if isinstance(c, dict) else []}
                        for c in context.research_data.cities[:5]
                    ],
                    "landmarks": [
                        {"name": l.get('name', '') if isinstance(l, dict) else str(l),
                         "description": l.get('description', '') if isinstance(l, dict) else '',
                         "best_time": l.get('best_time', '') if isinstance(l, dict) else '',
                         "duration": l.get('duration', '') if isinstance(l, dict) else ''}
                        for l in context.research_data.landmarks[:10]
                    ],
                    "attractions": [
                        {"name": a.get('name', '') if isinstance(a, dict) else str(a), 
                         "description": a.get('description', '') if isinstance(a, dict) else '', 
                         "rating": a.get('rating', 0) if isinstance(a, dict) else 0,
                         "best_time": a.get('best_time', '') if isinstance(a, dict) else '',
                         "duration": a.get('duration', '') if isinstance(a, dict) else '',
                         "traveler_type": a.get('traveler_type', 'all') if isinstance(a, dict) else 'all'}
                        for a in context.research_data.attractions[:20]
                    ],
                    "restaurants": [
                        {"name": r.get('name', '') if isinstance(r, dict) else str(r),
                         "cuisine": r.get('cuisine', '') if isinstance(r, dict) else '',
                         "rating": r.get('rating', 0) if isinstance(r, dict) else 0,
                         "price_range": r.get('price_range', '$$') if isinstance(r, dict) else '$$',
                         "specialty": r.get('specialty', '') if isinstance(r, dict) else ''}
                        for r in context.research_data.restaurants[:15]
                    ],
                    "local_foods": [
                        {"name": f.get('name', '') if isinstance(f, dict) else str(f),
                         "description": f.get('description', '') if isinstance(f, dict) else '',
                         "where_to_try": f.get('where_to_try', '') if isinstance(f, dict) else '',
                         "price_range": f.get('price_range', '$$') if isinstance(f, dict) else '$$'}
                        for f in context.research_data.local_foods[:10]
                    ],
                    "hidden_gems": [
                        {"name": g.get('name', '') if isinstance(g, dict) else str(g),
                         "description": g.get('description', '') if isinstance(g, dict) else '',
                         "type": g.get('type', 'local_spot') if isinstance(g, dict) else 'local_spot',
                         "traveler_type": g.get('traveler_type', 'all') if isinstance(g, dict) else 'all'}
                        for g in context.research_data.hidden_gems[:8]
                    ],
                    "seasonal_highlights": [
                        {"season": s.get('season', '') if isinstance(s, dict) else '',
                         "activity": s.get('activity', '') if isinstance(s, dict) else '',
                         "description": s.get('description', '') if isinstance(s, dict) else ''}
                        for s in context.research_data.seasonal_highlights[:8]
                    ],
                    "traveler_type_activities": context.research_data.traveler_type_activities,
                },
            },
            "booking_agent": {
                "stats": {
                    "hotels": booking_result['stats']['hotels'],
                    "flights": booking_result['stats']['flights'],
                    "activities": booking_result['stats']['activities'],
                },
                "logs": booking_result['logs'],
                "booking_data": {
                    "hotels": [{"name": h.get('name', 'Hotel'), "confirmation": h.get('confirmation', ''), "price": h.get('price', 0)} for h in context.booking_data.hotels],
                    "flights": [{"name": f.get('route', 'Flight'), "confirmation": f.get('confirmation', ''), "price": f.get('price', 0)} for f in context.booking_data.flights],
                    "activities": [{"name": a.get('name', 'Activity'), "confirmation": a.get('confirmation', ''), "price": a.get('price', 0), "date": a.get('date', '')} for a in context.booking_data.activities],
                },
            },
            "itinerary": _format_itinerary_for_frontend(context_dict['itinerary']),
        }
        
        print(f"✅ Planning complete! Budget: ${context_dict['budget']['spent']:,.2f} / ${context_dict['budget']['total']:,.2f}")
        return response
        
    except Exception as e:
        print(f"⚠️ Error in generate_trip_plan: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


def _generate_budget_status(budget: dict) -> str:
    """Generate human-readable budget status"""
    remaining = budget['remaining']
    total = budget['total']
    spent = budget['spent']
    percentage = (spent / total * 100) if total > 0 else 0
    
    if remaining < 0:
        return f"⚠️ Over budget by ${abs(remaining):,.2f}"
    elif percentage >= 90:
        return f"${remaining:,.2f} remaining • Near limit"
    else:
        upgrade_ops = int(remaining / 100)
        return f"${remaining:,.2f} under budget • {upgrade_ops} upgrade opportunities"


def _format_itinerary_for_frontend(itinerary: list) -> list:
    """
    Convert day-wise itinerary to flat list format expected by frontend simulation.
    Frontend will group by day.
    """
    flat_list = []
    for day_data in itinerary:
        day = day_data['day']
        for activity in day_data['activities']:
            flat_list.append({
                "time": activity['time'],
                "activity": activity['activity'],
                "description": activity['description'],
                "icon": activity['icon'],
                "cost": activity['cost'],
                "day": day,
                "category": activity.get('category', 'activity'),
            })
    return flat_list