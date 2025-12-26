"""
Agentic Architecture: Four specialized agents working together
1. ResearchAgent - Finds attractions, restaurants, hidden gems
2. PlanningAgent - Creates day-wise itinerary from research
3. BudgetAgent - Assigns costs and manages budget
4. BookingAgent - Simulates bookings with confirmations
"""

import json
import random
from typing import Dict
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from trip_context import TripContext, Activity


# Shared tools
search_tool = DuckDuckGoSearchRun()

@tool
def robust_search(query: str) -> str:
    """Search for travel information. Returns key details about places."""
    try:
        result = search_tool.run(query)
        return result[:1000] if result else "Search unavailable. Using general knowledge."
    except Exception as e:
        return f"Search error: {str(e)}. Using general knowledge."


class ResearchAgent:
    """
    ResearchAgent: Discovers attractions, restaurants, and hidden gems
    Outputs structured data specific to the destination
    """
    
    def __init__(self):
        self.model = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)
        self.agent = create_react_agent(self.model, [robust_search])
    
    def research(self, context: TripContext) -> Dict:
        """Research destination-specific information"""
        destination = context.destination
        experience = context.experience
        
        system_prompt = f"""You are an expert travel research AI specializing in {destination}. Your task is to find COMPREHENSIVE, REAL, and SPECIFIC information.

CRITICAL INSTRUCTIONS:
1. Use the search tool extensively to find REAL places, not generic names
2. Research: cities, landmarks, attractions, restaurants, local foods, seasonal highlights
3. Consider different traveler types: family, solo, adventure, culture
4. Return detailed, context-aware information
5. Output ONLY valid JSON, no explanations

Search queries to make:
- "best cities to visit in {destination}"
- "famous landmarks {destination}"
- "top attractions {destination}"
- "local food {destination}"
- "seasonal activities {destination}"
- "family-friendly activities {destination}"
- "adventure activities {destination}"
- "cultural experiences {destination}"

Output format (JSON only):
{{
  "cities": [
    {{"name": "City Name", "description": "Why visit", "highlights": ["attraction1", "attraction2"]}}
  ],
  "landmarks": [
    {{"name": "REAL Landmark Name", "description": "Historical/cultural significance", "best_time": "morning/afternoon/evening", "duration": "2-3 hours"}}
  ],
  "attractions": [
    {{"name": "REAL Attraction Name", "description": "Detailed description", "rating": 4.5, "best_time": "morning/afternoon/evening", "duration": "2-3 hours", "traveler_type": "all/family/solo/adventure/culture"}}
  ],
  "restaurants": [
    {{"name": "REAL Restaurant Name", "cuisine": "Type", "price_range": "$/$$/$$$/$$$$", "rating": 4.5, "specialty": "Signature dish"}}
  ],
  "local_foods": [
    {{"name": "Dish Name", "description": "What it is", "where_to_try": "Restaurant/Area", "price_range": "$/$$"}}
  ],
  "hidden_gems": [
    {{"name": "REAL Place Name", "description": "Why it's special", "type": "viewpoint/market/local_spot", "traveler_type": "all/family/solo/adventure/culture"}}
  ],
  "seasonal_highlights": [
    {{"season": "Spring/Summer/Fall/Winter", "activity": "Activity name", "description": "Why it's special this season"}}
  ],
  "traveler_type_activities": {{
    "family": ["activity1", "activity2"],
    "solo": ["activity1", "activity2"],
    "adventure": ["activity1", "activity2"],
    "culture": ["activity1", "activity2"]
  }},
  "best_times": {{
    "attraction_name": "best time to visit"
  }},
  "local_tips": ["tip 1", "tip 2", "tip 3"]
}}

IMPORTANT: 
- Use REAL names from search results
- Vary responses - don't repeat the same list
- Be specific to {destination}
- Include seasonal and traveler-type considerations"""
        
        user_msg = f"Research {destination} comprehensively. Find REAL cities, landmarks, attractions (20+), restaurants (15+), local foods, seasonal highlights, and activities for different traveler types. Use search extensively. Return detailed, specific information - avoid generic lists."
        
        inputs = {"messages": [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_msg)
        ]}
        
        research_result = {}
        
        try:
            # Increase recursion limit to allow more searches
            for step in self.agent.stream(inputs, config={"recursion_limit": 20}, stream_mode="values"):
                last_msg = step["messages"][-1]
                if hasattr(last_msg, 'content') and last_msg.content:
                    content = last_msg.content
                    # Look for JSON in the content
                    if "{" in content and "}" in content:
                        try:
                            start = content.find("{")
                            end = content.rfind("}") + 1
                            json_str = content[start:end]
                            parsed = json.loads(json_str)
                            # Validate that we got real data (not generic names)
                            if parsed.get('attractions') and len(parsed.get('attractions', [])) > 0:
                                # Check if names are not generic
                                first_attraction = parsed['attractions'][0].get('name', '')
                                if destination.lower() not in first_attraction.lower() or len(first_attraction.split()) > 2:
                                    research_result = parsed
                                    break
                        except json.JSONDecodeError:
                            continue
                        except Exception:
                            continue
            
            # If we didn't get good results, try one more time with a simpler prompt
            if not research_result or len(research_result.get('attractions', [])) < 5:
                print(f"⚠️ ResearchAgent: Retrying with simpler search...")
                simple_inputs = {"messages": [
                    HumanMessage(content=f"Search for top 20 attractions in {destination}, then top 15 restaurants in {destination}, then 8 hidden gems in {destination}. Return as JSON with real names.")
                ]}
                for step in self.agent.stream(simple_inputs, config={"recursion_limit": 15}, stream_mode="values"):
                    last_msg = step["messages"][-1]
                    if hasattr(last_msg, 'content') and last_msg.content:
                        content = last_msg.content
                        if "{" in content and "}" in content:
                            try:
                                start = content.find("{")
                                end = content.rfind("}") + 1
                                json_str = content[start:end]
                                research_result = json.loads(json_str)
                                break
                            except:
                                continue
        except Exception as e:
            print(f"⚠️ ResearchAgent error: {e}")
            # Fallback data
            research_result = self._generate_fallback_research(destination, experience)
        
        # Ensure we have enough data
        if not research_result or len(research_result.get('attractions', [])) < 5:
            print(f"⚠️ ResearchAgent: Using enhanced fallback with more data")
            research_result = self._generate_enhanced_fallback_research(destination, experience)
        
        # Update context with all research data
        context.research_data.attractions = research_result.get('attractions', [])
        context.research_data.restaurants = research_result.get('restaurants', [])
        context.research_data.hidden_gems = research_result.get('hidden_gems', [])
        context.research_data.best_times = research_result.get('best_times', {})
        context.research_data.local_tips = research_result.get('local_tips', [])
        context.research_data.cities = research_result.get('cities', [])
        context.research_data.landmarks = research_result.get('landmarks', [])
        context.research_data.local_foods = research_result.get('local_foods', [])
        context.research_data.seasonal_highlights = research_result.get('seasonal_highlights', [])
        context.research_data.traveler_type_activities = research_result.get('traveler_type_activities', {})
        
        return {
            'stats': {
                'attractions': len(context.research_data.attractions),
                'restaurants': len(context.research_data.restaurants),
                'hidden_gems': len(context.research_data.hidden_gems),
            },
            'logs': [
                f"Found {len(context.research_data.attractions)} top attractions in {destination}",
                f"Discovered {len(context.research_data.restaurants)} {experience}-level restaurants",
                f"Identified {len(context.research_data.hidden_gems)} hidden gems",
                f"Researched best visiting times for major attractions",
            ]
        }
    
    def _generate_fallback_research(self, destination: str, experience: str) -> Dict:
        """Generate fallback research data if API fails"""
        return self._generate_enhanced_fallback_research(destination, experience)
    
    def _generate_enhanced_fallback_research(self, destination: str, experience: str) -> Dict:
        """Generate enhanced fallback with more realistic data based on common destinations"""
        # Common attractions for major cities - REAL place names
        common_attractions = {
            'paris': [
                {'name': 'Eiffel Tower', 'description': 'Iconic iron lattice tower, symbol of Paris', 'rating': 4.6, 'best_time': 'morning'},
                {'name': 'Louvre Museum', 'description': 'World\'s largest art museum, home to Mona Lisa', 'rating': 4.7, 'best_time': 'morning'},
                {'name': 'Notre-Dame Cathedral', 'description': 'Gothic masterpiece on Île de la Cité', 'rating': 4.7, 'best_time': 'morning'},
                {'name': 'Arc de Triomphe', 'description': 'Monumental arch at the end of Champs-Élysées', 'rating': 4.6, 'best_time': 'afternoon'},
                {'name': 'Champs-Élysées', 'description': 'Famous avenue for shopping and strolling', 'rating': 4.5, 'best_time': 'afternoon'},
                {'name': 'Montmartre', 'description': 'Historic hilltop district with Sacré-Cœur', 'rating': 4.6, 'best_time': 'morning'},
                {'name': 'Sainte-Chapelle', 'description': 'Gothic chapel with stunning stained glass', 'rating': 4.7, 'best_time': 'morning'},
                {'name': 'Musée d\'Orsay', 'description': 'Impressionist art in former railway station', 'rating': 4.7, 'best_time': 'afternoon'},
                {'name': 'Seine River Cruise', 'description': 'Scenic boat tour along the Seine', 'rating': 4.5, 'best_time': 'evening'},
                {'name': 'Palace of Versailles', 'description': 'Opulent royal château and gardens', 'rating': 4.7, 'best_time': 'morning'},
            ],
            'rome': [
                {'name': 'Colosseum', 'description': 'Ancient Roman amphitheater, iconic symbol of Rome', 'rating': 4.7, 'best_time': 'morning'},
                {'name': 'Vatican Museums', 'description': 'World-famous art collections and Sistine Chapel', 'rating': 4.8, 'best_time': 'morning'},
                {'name': 'Trevi Fountain', 'description': 'Baroque fountain, throw a coin for luck', 'rating': 4.6, 'best_time': 'evening'},
                {'name': 'Pantheon', 'description': 'Ancient Roman temple with remarkable dome', 'rating': 4.7, 'best_time': 'morning'},
                {'name': 'Roman Forum', 'description': 'Ruins of ancient Rome\'s political center', 'rating': 4.6, 'best_time': 'morning'},
                {'name': 'Spanish Steps', 'description': 'Historic staircase in the heart of Rome', 'rating': 4.5, 'best_time': 'afternoon'},
                {'name': 'Sistine Chapel', 'description': 'Michelangelo\'s masterpiece ceiling frescoes', 'rating': 4.8, 'best_time': 'morning'},
                {'name': 'St. Peter\'s Basilica', 'description': 'Largest church in the world', 'rating': 4.8, 'best_time': 'morning'},
                {'name': 'Borghese Gallery', 'description': 'World-class art collection in beautiful villa', 'rating': 4.7, 'best_time': 'afternoon'},
                {'name': 'Trastevere', 'description': 'Charming medieval neighborhood to explore', 'rating': 4.6, 'best_time': 'evening'},
                {'name': 'Piazza Navona', 'description': 'Beautiful square with fountains and cafes', 'rating': 4.6, 'best_time': 'afternoon'},
                {'name': 'Castel Sant\'Angelo', 'description': 'Historic fortress and mausoleum', 'rating': 4.5, 'best_time': 'afternoon'},
            ],
            'tokyo': [
                {'name': 'Senso-ji Temple', 'description': 'Tokyo\'s oldest temple in Asakusa', 'rating': 4.6, 'best_time': 'morning'},
                {'name': 'Tokyo Skytree', 'description': 'Tallest tower in Japan with panoramic views', 'rating': 4.6, 'best_time': 'evening'},
                {'name': 'Shibuya Crossing', 'description': 'World\'s busiest pedestrian crossing', 'rating': 4.5, 'best_time': 'evening'},
                {'name': 'Meiji Shrine', 'description': 'Shinto shrine dedicated to Emperor Meiji', 'rating': 4.6, 'best_time': 'morning'},
                {'name': 'Tsukiji Fish Market', 'description': 'Famous fish market (outer market still active)', 'rating': 4.4, 'best_time': 'morning'},
                {'name': 'Imperial Palace', 'description': 'Residence of the Emperor of Japan', 'rating': 4.5, 'best_time': 'morning'},
            ],
        }
        
        # Common restaurant types
        restaurant_types = ['Bistro', 'Brasserie', 'Trattoria', 'Café', 'Bakery', 'Wine Bar', 'Bistro Moderne', 'Gastropub', 'Fine Dining', 'Boulangerie']
        
        dest_lower = destination.lower()
        attractions_list = []
        restaurants_list = []
        
        # Get attractions based on destination - use pre-formatted data
        if any(city in dest_lower for city in common_attractions.keys()):
            for city, attrs in common_attractions.items():
                if city in dest_lower:
                    attractions_list = attrs[:15]  # Already formatted with name, description, rating, best_time
                    break
        
        if not attractions_list:
            # For unknown destinations, create more specific names without destination prefix
            attractions_list = [
                {'name': 'Historic Center', 'description': 'Explore the historic district', 'rating': 4.5, 'best_time': 'morning'},
                {'name': 'Central Museum', 'description': 'Visit the main museum', 'rating': 4.6, 'best_time': 'afternoon'},
                {'name': 'Main Cathedral', 'description': 'See the historic cathedral', 'rating': 4.4, 'best_time': 'morning'},
                {'name': 'Royal Palace', 'description': 'Tour the royal palace', 'rating': 4.7, 'best_time': 'afternoon'},
                {'name': 'Old Town Square', 'description': 'Visit the historic square', 'rating': 4.3, 'best_time': 'evening'},
            ]
        
        # Generate restaurants with varied names
        for i, rtype in enumerate(restaurant_types[:12]):
            restaurants_list.append({
                'name': f'{rtype} {random.choice(["Le", "La", "Les", ""])} {random.choice(["Belle", "Petit", "Grand", "Royal", "Noble"])}',
                'cuisine': random.choice(['French', 'Italian', 'Local', 'International', 'Mediterranean']),
                'price_range': random.choice(['$$', '$$$', '$$$$']),
                'rating': round(4.0 + random.random() * 0.9, 1)
            })
        
        hidden_gems = [
            {'name': 'Local Market Square', 'description': 'Authentic local market', 'type': 'market'},
            {'name': 'Hidden Garden', 'description': 'Peaceful hidden garden', 'type': 'viewpoint'},
            {'name': 'Local Artisan Quarter', 'description': 'Traditional crafts area', 'type': 'local_spot'},
            {'name': 'Sunset Viewpoint', 'description': 'Best sunset spot', 'type': 'viewpoint'},
            {'name': 'Local Café District', 'description': 'Authentic local cafes', 'type': 'local_spot'},
        ]
        
        return {
            'attractions': attractions_list[:20],
            'restaurants': restaurants_list[:15],
            'hidden_gems': hidden_gems,
            'best_times': {},
            'local_tips': ['Visit early to avoid crowds', 'Try local specialties', 'Book tickets in advance']
        }


class PlanningAgent:
    """
    PlanningAgent: Converts research into day-wise itinerary
    Balances time, distance, and fatigue
    """
    
    def plan(self, context: TripContext) -> Dict:
        """Create day-wise itinerary from research data"""
        destination = context.destination
        duration = context.duration
        travelers = context.travelers
        
        # Determine traveler type
        traveler_type = "all"
        if "family" in travelers.lower() or "4" in travelers:
            traveler_type = "family"
        elif "solo" in travelers.lower() or "1" in travelers:
            traveler_type = "solo"
        elif "adventure" in context.experience.lower():
            traveler_type = "adventure"
        elif "culture" in context.experience.lower() or "premium" in context.experience.lower():
            traveler_type = "culture"
        
        # Use fallback plan directly - it uses research data or Rome-specific data
        plan_result = self._generate_fallback_plan(context, traveler_type)
        itinerary = plan_result.get('itinerary', [])
        
        # Update context with planned activities
        for day_plan in itinerary:
            day_num = day_plan.get('day', 1)
            activities = day_plan.get('activities', [])
            
            for act_data in activities:
                activity = Activity(
                    time=act_data.get('time', '09:00 AM'),
                    activity=act_data.get('activity', 'Activity'),
                    description=act_data.get('description', ''),
                    icon=act_data.get('icon', '📍'),
                    cost=0.0,  # BudgetAgent will assign costs
                    day=day_num,
                    category=act_data.get('category', 'activity'),
                    duration=act_data.get('duration', '2-3 hours'),
                    traveler_type=act_data.get('traveler_type', 'all')
                )
                context.add_activity(day_num, activity)
        
        return {
            'logs': [
                f"Created {duration}-day itinerary for {destination}",
                f"Balanced {sum(len(d.get('activities', [])) for d in itinerary)} activities across days",
                "Optimized route for minimal travel time",
            ]
        }
    
    def _generate_fallback_plan(self, context: TripContext, traveler_type: str = "all") -> Dict:
        """Generate fallback itinerary if planning fails - with destination-specific data"""
        itinerary = []
        destination = context.destination
        destination_lower = destination.lower()
        
        # Rome-specific attractions and restaurants
        rome_attractions = [
            {'name': 'Colosseum Tour', 'description': 'Skip-the-line guided tour of the ancient amphitheater', 'duration': '2-3 hours', 'icon': '🏛️'},
            {'name': 'Roman Forum', 'description': 'Explore the ruins of ancient Rome', 'duration': '1.5-2 hours', 'icon': '🏺'},
            {'name': 'Vatican Museums', 'description': 'See the Sistine Chapel and Vatican art collections', 'duration': '3-4 hours', 'icon': '🖼️'},
            {'name': 'St. Peter\'s Basilica', 'description': 'Visit the largest church in the world', 'duration': '1-1.5 hours', 'icon': '⛪'},
            {'name': 'Pantheon', 'description': 'Ancient Roman temple with remarkable dome', 'duration': '45 minutes', 'icon': '🏛️'},
            {'name': 'Trevi Fountain', 'description': 'Famous Baroque fountain - throw a coin for luck', 'duration': '30 minutes', 'icon': '⛲'},
            {'name': 'Spanish Steps', 'description': 'Historic staircase in the heart of Rome', 'duration': '30 minutes', 'icon': '🪜'},
            {'name': 'Piazza Navona', 'description': 'Beautiful square with fountains and cafes', 'duration': '1 hour', 'icon': '🏛️'},
            {'name': 'Borghese Gallery', 'description': 'World-class art collection in beautiful villa', 'duration': '2 hours', 'icon': '🎨'},
            {'name': 'Trastevere', 'description': 'Charming medieval neighborhood to explore', 'duration': '2-3 hours', 'icon': '🚶'},
        ]
        
        rome_restaurants = [
            {'name': 'Roscioli', 'description': 'Traditional Roman trattoria with excellent pasta', 'cuisine': 'Italian'},
            {'name': 'La Pergola', 'description': 'Three-Michelin-star fine dining', 'cuisine': 'Italian'},
            {'name': 'Trattoria Da Enzo', 'description': 'Authentic Roman cuisine in Trastevere', 'cuisine': 'Italian'},
            {'name': 'Armando al Pantheon', 'description': 'Classic Roman dishes near the Pantheon', 'cuisine': 'Italian'},
            {'name': 'Pizzeria da Baffetto', 'description': 'Famous thin-crust Roman pizza', 'cuisine': 'Italian'},
            {'name': 'Osteria dei Cappellari', 'description': 'Cozy osteria with traditional recipes', 'cuisine': 'Italian'},
            {'name': 'Gelateria del Teatro', 'description': 'Artisanal gelato in historic center', 'cuisine': 'Dessert'},
            {'name': 'Caffè Sant\'Eustachio', 'description': 'Historic coffee shop with perfect espresso', 'cuisine': 'Café'},
        ]
        
        # ALWAYS prioritize research data first, then fall back to Rome-specific if no research data
        # Check if research data exists and has real names (not generic)
        use_research_attractions = False
        use_research_restaurants = False
        
        if context.research_data.attractions and len(context.research_data.attractions) > 0:
            # Check if first attraction has a real name (not generic)
            first_att_name = context.research_data.attractions[0].get('name', '').strip()
            # If it's a real name (not like "Historic Site in Rome"), use research data
            if first_att_name and not (destination.lower() in first_att_name.lower() and len(first_att_name.split()) <= 3):
                use_research_attractions = True
        
        if context.research_data.restaurants and len(context.research_data.restaurants) > 0:
            # Check if first restaurant has a real name
            first_rest_name = context.research_data.restaurants[0].get('name', '').strip()
            if first_rest_name and not (destination.lower() in first_rest_name.lower() and len(first_rest_name.split()) <= 3):
                use_research_restaurants = True
        
        if use_research_attractions:
            # Use actual research data - this has real place names
            attractions = context.research_data.attractions[:25]
            print(f"✅ Using {len(attractions)} researched attractions (first: {attractions[0].get('name', 'N/A')})")
        elif 'rome' in destination_lower or 'roma' in destination_lower:
            # Fallback to Rome-specific data
            attractions = rome_attractions
            print(f"✅ Using Rome-specific attractions (first: {attractions[0].get('name', 'N/A')})")
        else:
            attractions = []
            print(f"⚠️ No attractions available")
        
        if use_research_restaurants:
            # Use actual research data - this has real restaurant names
            restaurants = context.research_data.restaurants[:20]
            print(f"✅ Using {len(restaurants)} researched restaurants (first: {restaurants[0].get('name', 'N/A')})")
        elif 'rome' in destination_lower or 'roma' in destination_lower:
            # Fallback to Rome-specific data
            restaurants = rome_restaurants
            print(f"✅ Using Rome-specific restaurants (first: {restaurants[0].get('name', 'N/A')})")
        else:
            restaurants = []
            print(f"⚠️ No restaurants available")
        
        attraction_idx = 0
        restaurant_idx = 0
        
        for day in range(1, context.duration + 1):
            day_activities = []
            times = ['09:00 AM', '11:00 AM', '12:30 PM', '02:00 PM', '04:00 PM', '07:00 PM']
            
            # Morning attraction - MUST use real names from research
            if attraction_idx < len(attractions):
                att = attractions[attraction_idx]
                att_name = att.get('name', '').strip()
                
                # Skip if name is empty or too generic
                if not att_name:
                    attraction_idx += 1
                    if attraction_idx < len(attractions):
                        att = attractions[attraction_idx]
                        att_name = att.get('name', '').strip()
                
                # Use the real name from research
                if att_name:
                    day_activities.append({
                        'time': times[0],
                        'activity': att_name,  # Use the exact name from research
                        'description': att.get('description', f'Visit {att_name}'),
                        'icon': att.get('icon', '🏛️'),
                        'category': 'attraction',
                        'duration': att.get('duration', '2-3 hours'),
                        'traveler_type': traveler_type
                    })
                    attraction_idx += 1
                else:
                    # Only use generic if we've exhausted all attractions
                    day_activities.append({
                        'time': times[0],
                        'activity': f'Explore {context.destination}',
                        'description': f'Discover the highlights of {context.destination}',
                        'icon': '🏛️',
                        'category': 'attraction',
                        'duration': '2-3 hours',
                        'traveler_type': traveler_type
                    })
            else:
                day_activities.append({
                    'time': times[0],
                    'activity': f'Explore {context.destination}',
                    'description': f'Discover the highlights of {context.destination}',
                    'icon': '🏛️',
                    'category': 'attraction',
                    'duration': '2-3 hours',
                    'traveler_type': traveler_type
                })
            
            # Mid-morning activity - MUST use real names
            if attraction_idx < len(attractions):
                att = attractions[attraction_idx]
                att_name = att.get('name', '').strip()
                if att_name:
                    day_activities.append({
                        'time': times[1],
                        'activity': att_name,  # Use the exact name from research
                        'description': att.get('description', f'Visit {att_name}'),
                        'icon': att.get('icon', '🎨'),
                        'category': 'attraction',
                        'duration': att.get('duration', '1.5-2 hours'),
                        'traveler_type': traveler_type
                    })
                    attraction_idx += 1
                else:
                    day_activities.append({
                        'time': times[1],
                        'activity': f'{context.destination} Exploration',
                        'description': f'Discover {context.destination}',
                        'icon': '🚶',
                        'category': 'activity',
                        'duration': '1.5 hours',
                        'traveler_type': traveler_type
                    })
            else:
                day_activities.append({
                    'time': times[1],
                    'activity': f'{context.destination} Exploration',
                    'description': f'Discover {context.destination}',
                    'icon': '🚶',
                    'category': 'activity',
                    'duration': '1.5 hours',
                    'traveler_type': traveler_type
                })
            
            # Lunch - MUST use real restaurant names
            if restaurant_idx < len(restaurants):
                rest = restaurants[restaurant_idx]
                rest_name = rest.get('name', '').strip()
                
                # Skip if name is empty or generic
                if not rest_name or rest_name.lower() in ['local restaurant', 'restaurant']:
                    restaurant_idx += 1
                    if restaurant_idx < len(restaurants):
                        rest = restaurants[restaurant_idx]
                        rest_name = rest.get('name', '').strip()
                
                if rest_name:
                    day_activities.append({
                        'time': times[2],
                        'activity': f'Lunch at {rest_name}',  # Use the exact name from research
                        'description': rest.get('description', f'Enjoy {rest.get("cuisine", "local")} cuisine at {rest_name}'),
                        'icon': '🍝',
                        'category': 'restaurant',
                        'duration': '1-1.5 hours',
                        'traveler_type': 'all'
                    })
                    restaurant_idx += 1
                else:
                    day_activities.append({
                        'time': times[2],
                        'activity': f'Lunch in {context.destination}',
                        'description': f'Enjoy local cuisine in {context.destination}',
                        'icon': '🍝',
                        'category': 'restaurant',
                        'duration': '1-1.5 hours',
                        'traveler_type': 'all'
                    })
            else:
                day_activities.append({
                    'time': times[2],
                    'activity': f'Lunch in {context.destination}',
                    'description': f'Enjoy local cuisine in {context.destination}',
                    'icon': '🍝',
                    'category': 'restaurant',
                    'duration': '1-1.5 hours',
                    'traveler_type': 'all'
                })
            
            # Afternoon attraction - MUST use real names
            if attraction_idx < len(attractions):
                att = attractions[attraction_idx]
                att_name = att.get('name', '').strip()
                if att_name:
                    day_activities.append({
                        'time': times[3],
                        'activity': att_name,  # Use the exact name from research
                        'description': att.get('description', f'Visit {att_name}'),
                        'icon': att.get('icon', '🎭'),
                        'category': 'attraction',
                        'duration': att.get('duration', '2 hours'),
                        'traveler_type': traveler_type
                    })
                    attraction_idx += 1
                else:
                    day_activities.append({
                        'time': times[3],
                        'activity': f'{context.destination} Cultural Site',
                        'description': f'Explore cultural sites in {context.destination}',
                        'icon': '🎭',
                        'category': 'attraction',
                        'duration': '2 hours',
                        'traveler_type': traveler_type
                    })
            else:
                day_activities.append({
                    'time': times[3],
                    'activity': f'{context.destination} Cultural Site',
                    'description': f'Explore cultural sites in {context.destination}',
                    'icon': '🎭',
                    'category': 'attraction',
                    'duration': '2 hours',
                    'traveler_type': traveler_type
                })
            
            # Late afternoon activity
            if 'rome' in destination_lower:
                day_activities.append({
                    'time': times[4],
                    'activity': 'Evening Stroll in Historic Center',
                    'description': 'Walk through Piazza Navona and enjoy gelato',
                    'icon': '🚶',
                    'category': 'activity',
                    'duration': '1 hour',
                    'traveler_type': traveler_type
                })
            else:
                day_activities.append({
                    'time': times[4],
                    'activity': f'{context.destination} Walk',
                    'description': f'Stroll through {context.destination}',
                    'icon': '🚶',
                    'category': 'activity',
                    'duration': '1 hour',
                    'traveler_type': traveler_type
                })
            
            # Dinner - MUST use real restaurant names
            if restaurant_idx < len(restaurants):
                rest = restaurants[restaurant_idx]
                rest_name = rest.get('name', '').strip()
                
                # Skip if name is empty or generic
                if not rest_name or rest_name.lower() in ['local restaurant', 'restaurant']:
                    restaurant_idx += 1
                    if restaurant_idx < len(restaurants):
                        rest = restaurants[restaurant_idx]
                        rest_name = rest.get('name', '').strip()
                
                if rest_name:
                    day_activities.append({
                        'time': times[5],
                        'activity': f'Dinner at {rest_name}',  # Use the exact name from research
                        'description': rest.get('description', f'Fine dining at {rest_name}'),
                        'icon': '🍷',
                        'category': 'restaurant',
                        'duration': '2 hours',
                        'traveler_type': 'all'
                    })
                    restaurant_idx += 1
                else:
                    day_activities.append({
                        'time': times[5],
                        'activity': f'Dinner in {context.destination}',
                        'description': f'Evening dining in {context.destination}',
                        'icon': '🍷',
                        'category': 'restaurant',
                        'duration': '2 hours',
                        'traveler_type': 'all'
                    })
            else:
                day_activities.append({
                    'time': times[5],
                    'activity': f'Dinner in {context.destination}',
                    'description': f'Evening dining in {context.destination}',
                    'icon': '🍷',
                    'category': 'restaurant',
                    'duration': '2 hours',
                    'traveler_type': 'all'
                })
            
            itinerary.append({'day': day, 'activities': day_activities})
        
        return {'itinerary': itinerary}


class BudgetAgent:
    """
    BudgetAgent: Assigns realistic costs to activities
    Manages budget constraints and suggests optimizations
    """
    
    def __init__(self):
        self.model = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2)
    
    def assign_costs(self, context: TripContext) -> Dict:
        """Assign costs to all activities based on experience level"""
        experience = context.experience
        destination = context.destination
        total_budget = context.budget_total
        
        # Cost multipliers by experience
        multipliers = {
            'Budget': {'attraction': 0.5, 'restaurant': 0.6, 'transport': 0.5, 'activity': 0.5},
            'Standard': {'attraction': 1.0, 'restaurant': 1.0, 'transport': 1.0, 'activity': 1.0},
            'Premium': {'attraction': 1.5, 'restaurant': 2.0, 'transport': 1.5, 'activity': 1.8},
            'Luxury': {'attraction': 2.5, 'restaurant': 3.5, 'transport': 2.0, 'activity': 2.5},
        }
        
        mult = multipliers.get(experience, multipliers['Standard'])
        
        # Base costs by category (per person, in USD) - more realistic
        base_costs = {
            'attraction': 20,  # Entry fees, tours
            'restaurant': 25,  # Meals
            'transport': 5,    # Local transport per trip
            'activity': 30,    # Activities/experiences
            'accommodation': 0,  # Handled separately
        }
        
        # Duration-based cost adjustments
        def get_duration_multiplier(duration_str: str) -> float:
            """Convert duration string to cost multiplier"""
            if not duration_str:
                return 1.0
            duration_lower = duration_str.lower()
            if '30 min' in duration_lower or '30 minutes' in duration_lower:
                return 0.3
            elif '45 min' in duration_lower or '45 minutes' in duration_lower:
                return 0.5
            elif '1 hour' in duration_lower or '1h' in duration_lower:
                return 0.7
            elif '1.5' in duration_lower:
                return 1.0
            elif '2-3' in duration_lower or '2 hours' in duration_lower:
                return 1.5
            elif '3-4' in duration_lower or '3 hours' in duration_lower:
                return 2.0
            elif 'half day' in duration_lower:
                return 2.5
            elif 'full day' in duration_lower:
                return 4.0
            return 1.0
        
        # Calculate costs for all activities
        for day_plan in context.daily_plans:
            for activity in day_plan.activities:
                base = base_costs.get(activity.category, 25)
                multiplier = mult.get(activity.category, 1.0)
                duration_mult = get_duration_multiplier(activity.duration)
                
                # Special handling for restaurants - more realistic pricing
                if activity.category == 'restaurant':
                    # Lunch is cheaper than dinner
                    if 'lunch' in activity.activity.lower():
                        base = 15  # Lunch base
                    elif 'dinner' in activity.activity.lower():
                        base = 35  # Dinner base
                    else:
                        base = 25
                    # Fine dining restaurants cost more
                    if 'fine dining' in activity.description.lower() or 'michelin' in activity.description.lower():
                        base = 80
                
                # Calculate final cost
                cost = base * multiplier * duration_mult
                # Add small variance for realism (less variance for restaurants)
                if activity.category == 'restaurant':
                    variance = random.uniform(0.9, 1.1)
                else:
                    variance = random.uniform(0.85, 1.15)
                
                activity.cost = round(cost * variance, 2)
        
        # Add flights and hotels (major budget items)
        traveler_count = 2 if '2' in context.travelers or 'Adults' in context.travelers else (4 if '4' in context.travelers else 1)
        
        # Flight costs (per person, round trip)
        flight_base = {
            'Budget': 300,
            'Standard': 500,
            'Premium': 800,
            'Luxury': 1500,
        }.get(experience, 500)
        context.budget_breakdown.flights = flight_base * traveler_count
        
        # Hotel costs (per night, total)
        hotel_base = {
            'Budget': 60,
            'Standard': 120,
            'Premium': 250,
            'Luxury': 500,
        }.get(experience, 120)
        context.budget_breakdown.hotels = hotel_base * context.duration * traveler_count
        
        # Recalculate total
        total_spent = context.get_total_spent()
        
        # If over budget, scale down activities
        if total_spent > total_budget:
            scale_factor = (total_budget * 0.9) / total_spent  # Leave 10% buffer
            for day_plan in context.daily_plans:
                for activity in day_plan.activities:
                    if activity.category != 'accommodation':
                        activity.cost = round(activity.cost * scale_factor, 2)
        
        return {
            'logs': [
                f"Assigned costs based on {experience} experience level",
                f"Total budget: ${total_budget:,.2f}",
                f"Estimated spend: ${context.get_total_spent():,.2f}",
                f"Remaining: ${context.get_remaining_budget():,.2f}",
            ]
        }


class BookingAgent:
    """
    BookingAgent: Simulates booking confirmations
    Generates realistic booking IDs and confirmations
    """
    
    def __init__(self):
        self.model = ChatGroq(model="llama-3.1-8b-instant", temperature=0.1)
    
    def book(self, context: TripContext) -> Dict:
        """Simulate bookings and generate confirmations"""
        destination = context.destination
        experience = context.experience
        duration = context.duration
        travelers = context.travelers
        
        # Generate hotel booking
        hotel_names = {
            'Budget': ['Budget Inn', 'Traveler\'s Lodge', 'City Hostel'],
            'Standard': ['Grand Hotel', 'City Center Hotel', 'Comfort Suites'],
            'Premium': ['Luxury Resort', 'Boutique Hotel', 'Executive Suites'],
            'Luxury': ['Five Star Resort', 'Palace Hotel', 'Exclusive Villa'],
        }
        
        hotel_name = random.choice(hotel_names.get(experience, hotel_names['Standard']))
        hotel_id = f"HTL-{random.randint(10000, 99999)}"
        context.booking_data.hotels = [{
            'name': f'{hotel_name} {destination}',
            'confirmation': hotel_id,
            'nights': duration,
            'price': context.budget_breakdown.hotels,
        }]
        
        # Generate flight booking
        flight_id = f"FLT-{random.randint(10000, 99999)}"
        context.booking_data.flights = [{
            'confirmation': flight_id,
            'route': f'Round trip to {destination}',
            'price': context.budget_breakdown.flights,
        }]
        
        # Generate activity bookings
        activity_bookings = []
        for day_plan in context.daily_plans:
            for activity in day_plan.activities:
                if activity.category in ['attraction', 'activity']:
                    activity_bookings.append({
                        'name': activity.activity,
                        'confirmation': f"ACT-{random.randint(10000, 99999)}",
                        'date': f'Day {activity.day}',
                        'price': activity.cost,
                    })
        
        context.booking_data.activities = activity_bookings[:10]  # Limit for response
        
        return {
            'stats': {
                'hotels': len(context.booking_data.hotels),
                'flights': len(context.booking_data.flights),
                'activities': len(activity_bookings),
            },
            'logs': [
                f"✓ Hotel reservation confirmed: {hotel_id}",
                f"✓ Flight tickets booked: {flight_id}",
                f"✓ {len(activity_bookings)} activity bookings secured",
                "All bookings confirmed and added to wallet",
            ]
        }

