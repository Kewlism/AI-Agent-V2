# AI Travel Agent Command Center

A fully interactive Next.js dashboard for an AI-powered travel planning and booking system.

## Features

### 🎯 Core Functionality
- **Global State Management**: Zustand store managing trip details, multi-day itinerary, budget, and agent logs
- **Interactive Agent Workspaces**: Clickable modals showing live terminal views for Research and Booking agents
- **Dynamic Multi-Day Itinerary**: Tabbed interface with expandable activity cards
- **Real-time Budget Tracking**: Dynamic progress bar with warnings when budget is exceeded
- **Simulated AI Workflow**: Realistic typing effects and incremental updates

### 🛠️ Tech Stack
- **Next.js 14** with App Router
- **TypeScript** for type safety
- **Zustand** for state management
- **Radix UI** components (Dialog, Tabs, Progress)
- **Tailwind CSS** for styling
- **Lucide React** for icons

## Getting Started

### Installation

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Backend Integration

The dashboard connects to a Flask backend API at `/api/plan_trip`. Make sure your Flask server is running on port 5000.

To run the backend:
```bash
python3 server.py
```

## Project Structure

```
├── app/
│   ├── page.tsx          # Main dashboard page
│   ├── layout.tsx        # Root layout
│   └── globals.css       # Global styles
├── components/
│   ├── AgentCard.tsx     # Agent card component
│   ├── AgentModal.tsx    # Agent workspace modal
│   ├── BudgetProgress.tsx # Budget progress bar
│   └── MultiDayItinerary.tsx # Multi-day itinerary tabs
├── hooks/
│   └── useAgentSimulation.ts # AI workflow simulation hook
├── store/
│   └── useTravelStore.ts # Zustand state store
└── lib/
    └── utils.ts          # Utility functions
```

## Key Features Explained

### State Management
The Zustand store (`useTravelStore`) manages:
- Trip details (destination, duration, travelers, experience, budget)
- Multi-day itinerary structure
- Real-time budget tracking
- Agent states and logs
- UI state (modals, planning status)

### Agent Simulation
The `useAgentSimulation` hook creates a realistic workflow:
1. Research agent starts scanning
2. Incrementally updates stats (attractions, restaurants, hidden gems)
3. Booking agent begins processing
4. Activities are added day-by-day with typing effects
5. Budget updates in real-time as items are added

### Interactive Modals
Click on either agent card to open a detailed workspace showing:
- Live terminal view with logs
- Real-time stats
- For Research Agent: Approval/rejection interface
- For Booking Agent: Drafting and confirmed states

### Multi-Day Itinerary
- Tabbed interface for each day
- Expandable activity cards with details
- Cost display for each activity
- Drag-and-drop ready structure (can be enhanced)

## Customization

### Adding Drag-and-Drop
To enable drag-and-drop between days, install `@dnd-kit/core` and integrate with the `moveActivity` action in the store.

### Styling
All components use Tailwind CSS. Modify colors, spacing, and effects in component files or extend the Tailwind config.

### Backend Integration
Update the API endpoint in `app/page.tsx` if your backend runs on a different port or path.

## License

MIT

