export const boardLanes = [
  {
    name: 'Open',
    cards: [
      { priority: 'Urgent', title: 'Cannot connect to the VPN', category: 'IT', date: '2026-12-20T13:30:00Z' },
      { priority: 'Medium', title: 'Meeting room lights flicker', category: 'Facilities', date: '2026-12-20T14:15:00Z' },
    ],
  },
  {
    name: 'In Progress',
    cards: [
      { priority: 'High', title: 'Shared printer is offline', category: 'IT', date: '2026-12-19T13:10:00Z' },
      { priority: 'Low', title: 'Update emergency contact details', category: 'HR', date: '2026-12-20T15:00:00Z' },
    ],
  },
  {
    name: 'Resolved',
    cards: [
      { priority: 'Medium', title: 'Replace damaged desk chair', category: 'Facilities', date: '2026-12-18T16:20:00Z' },
      { priority: 'High', title: 'Restore shared folder access', category: 'IT', date: '2026-12-19T14:25:00Z' },
    ],
  },
  {
    name: 'Closed',
    cards: [
      { priority: 'Low', title: 'Request a copy of the holiday policy', category: 'HR', date: '2026-12-17T12:45:00Z' },
      { priority: 'Medium', title: 'Fix the break room door latch', category: 'Facilities', date: '2026-12-18T17:35:00Z' },
    ],
  },
] as const
