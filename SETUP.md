# Setup Instructions

## Quick Start

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Run the Development Server**
   ```bash
   npm run dev
   ```

3. **Start the Backend Server** (in a separate terminal)
   ```bash
   python3 server.py
   ```

4. **Open your browser**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Features Overview

### ✅ Implemented Features

1. **Global State Management (Zustand)**
   - Trip details (destination, duration, travelers, experience, budget)
   - Multi-day itinerary structure
   - Real-time budget tracking
   - Agent states and logs
   - UI state management

2. **Interactive Agent Workspaces**
   - Click on Research Agent card → Opens modal with live terminal
   - Click on Booking Agent card → Opens modal with booking status
   - Real-time log updates
   - Approval/rejection interface for Research Agent
   - Drafting and confirmed states for Booking Agent

3. **Dynamic Multi-Day Itinerary**
   - Tabbed interface (Day 1, Day 2, etc.)
   - Expandable activity cards
   - Cost display per activity
   - Structure ready for drag-and-drop enhancement

4. **Functional Budget System**
   - Real-time progress bar
   - Color-coded warnings (green/yellow/red)
   - Automatic status updates
   - Over-budget alerts

5. **Simulated AI Workflow**
   - Typing effects for activities
   - Incremental stat updates
   - Realistic delays and animations
   - Day-by-day itinerary building

## Customization

### Adding Drag-and-Drop

To enable drag-and-drop between days:

```bash
npm install @dnd-kit/core @dnd-kit/sortable
```

Then update `MultiDayItinerary.tsx` to use the drag-and-drop functionality.

### Styling

All components use Tailwind CSS. Modify:
- Colors: Update Tailwind classes in component files
- Glassmorphism: Already applied via `globals.css`
- Spacing: Adjust padding/margin classes

### Backend Integration

The dashboard connects to `/api/plan_trip`. Update the fetch URL in `app/page.tsx` if needed.

## Troubleshooting

### Port Already in Use
If port 3000 is taken:
```bash
PORT=3001 npm run dev
```

### Module Not Found
Make sure all dependencies are installed:
```bash
npm install
```

### TypeScript Errors
Run type checking:
```bash
npx tsc --noEmit
```

## Next Steps

- Add drag-and-drop functionality
- Implement real-time WebSocket updates
- Add user authentication
- Enhance mobile responsiveness
- Add export/import functionality

