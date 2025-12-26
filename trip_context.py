"""
TripContext: Central state management for agentic travel planning system.
All agents share this context to maintain consistency and enable coordination.
"""

from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime


@dataclass
class Activity:
    """Represents a single activity in the itinerary"""
    time: str
    activity: str
    description: str
    icon: str
    cost: float
    day: int
    category: str  # 'attraction', 'restaurant', 'transport', 'activity', 'accommodation'
    duration: str = "2-3 hours"  # Time allocation for activity
    traveler_type: str = "all"  # 'family', 'solo', 'adventure', 'culture', 'all'


@dataclass
class DayPlan:
    """Represents a full day's itinerary"""
    day: int
    activities: List[Activity] = field(default_factory=list)
    total_cost: float = 0.0


@dataclass
class BudgetBreakdown:
    """Detailed budget by category"""
    flights: float = 0.0
    hotels: float = 0.0
    food: float = 0.0
    activities: float = 0.0
    transport: float = 0.0
    
    def total(self) -> float:
        return self.flights + self.hotels + self.food + self.activities + self.transport


@dataclass
class ResearchData:
    """Data collected by ResearchAgent"""
    attractions: List[Dict] = field(default_factory=list)
    restaurants: List[Dict] = field(default_factory=list)
    hidden_gems: List[Dict] = field(default_factory=list)
    best_times: Dict = field(default_factory=dict)
    local_tips: List[str] = field(default_factory=list)
    cities: List[Dict] = field(default_factory=list)  # Recommended cities to visit
    landmarks: List[Dict] = field(default_factory=list)  # Famous landmarks
    local_foods: List[Dict] = field(default_factory=list)  # Local food experiences
    seasonal_highlights: List[Dict] = field(default_factory=list)  # Seasonal activities
    traveler_type_activities: Dict = field(default_factory=dict)  # Activities by traveler type


@dataclass
class BookingData:
    """Data from BookingAgent"""
    hotels: List[Dict] = field(default_factory=list)
    flights: List[Dict] = field(default_factory=list)
    activities: List[Dict] = field(default_factory=list)


class TripContext:
    """
    Central context shared by all agents.
    Maintains trip state, itinerary, budget, and agent outputs.
    """
    
    def __init__(self, destination: str, duration: int, travelers: str, experience: str):
        self.destination = destination
        self.duration = duration
        self.travelers = travelers
        self.experience = experience
        
        # Calculate budget based on experience level
        self.budget_total = self._calculate_budget(experience, duration, travelers)
        
        # Core data structures
        self.research_data = ResearchData()
        self.booking_data = BookingData()
        self.daily_plans: List[DayPlan] = [DayPlan(day=i+1) for i in range(duration)]
        self.budget_breakdown = BudgetBreakdown()
        
        # Metadata
        self.created_at = datetime.now()
        self.trip_title = ""
        
    def _calculate_budget(self, experience: str, duration: int, travelers: str) -> float:
        """Calculate total budget based on experience level, duration, and travelers"""
        # Base daily budget per person
        base_daily = {
            'Budget': 100,
            'Standard': 200,
            'Premium': 400,
            'Luxury': 800
        }.get(experience, 200)
        
        # Parse traveler count
        traveler_count = 1
        if '2' in travelers or 'Adults' in travelers:
            traveler_count = 2
        elif '4' in travelers or 'Family' in travelers:
            traveler_count = 4
            
        return base_daily * duration * traveler_count
    
    def add_activity(self, day: int, activity: Activity):
        """Add an activity to a specific day"""
        if 1 <= day <= self.duration:
            day_plan = self.daily_plans[day - 1]
            day_plan.activities.append(activity)
            day_plan.total_cost += activity.cost
            
            # Update budget breakdown
            category_map = {
                'attraction': 'activities',
                'restaurant': 'food',
                'transport': 'transport',
                'activity': 'activities',
                'accommodation': 'hotels'
            }
            category = category_map.get(activity.category, 'activities')
            setattr(self.budget_breakdown, category, 
                   getattr(self.budget_breakdown, category) + activity.cost)
    
    def get_total_spent(self) -> float:
        """Calculate total spent across all categories"""
        return self.budget_breakdown.total()
    
    def get_remaining_budget(self) -> float:
        """Calculate remaining budget"""
        return self.budget_total - self.get_total_spent()
    
    def to_dict(self) -> Dict:
        """Convert context to dictionary for JSON serialization"""
        return {
            'trip_title': self.trip_title,
            'destination': self.destination,
            'duration': self.duration,
            'travelers': self.travelers,
            'experience': self.experience,
            'budget': {
                'total': self.budget_total,
                'spent': self.get_total_spent(),
                'remaining': self.get_remaining_budget(),
                'breakdown': {
                    'flights': self.budget_breakdown.flights,
                    'hotels': self.budget_breakdown.hotels,
                    'food': self.budget_breakdown.food,
                    'activities': self.budget_breakdown.activities,
                    'transport': self.budget_breakdown.transport,
                }
            },
            'itinerary': [
                {
                    'day': plan.day,
                    'activities': [
                        {
                            'time': act.time,
                            'activity': act.activity,
                            'description': act.description,
                            'icon': act.icon,
                            'cost': act.cost,
                            'category': act.category
                        }
                        for act in plan.activities
                    ],
                    'total_cost': plan.total_cost
                }
                for plan in self.daily_plans
            ],
            'research_data': {
                'attractions_count': len(self.research_data.attractions),
                'restaurants_count': len(self.research_data.restaurants),
                'hidden_gems_count': len(self.research_data.hidden_gems),
                'attractions': self.research_data.attractions[:10],  # Limit for response size
                'restaurants': self.research_data.restaurants[:10],
                'hidden_gems': self.research_data.hidden_gems[:5],
            },
            'booking_data': {
                'hotels_count': len(self.booking_data.hotels),
                'flights_count': len(self.booking_data.flights),
                'activities_count': len(self.booking_data.activities),
            }
        }

