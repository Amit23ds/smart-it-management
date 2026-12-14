# Frontend — AssetFlow

Next.js App Router, TypeScript, Tailwind CSS, TanStack Query, React Hook Form, Zod, Recharts and Lucide React. The local UI components are custom CSS rather than shadcn/ui; no external fonts or paid API services are used.

From this directory:

```bash
cp .env.example .env.local
npm install
npm run dev -- --port 3000
```

Start the FastAPI backend on port 8000 and PostgreSQL before opening http://localhost:3000. If the frontend origin or backend URL changes, update the backend CORS_ORIGINS and frontend NEXT_PUBLIC_API_URL, then restart both servers.

```bash
npm run typecheck
npm run build
```

The API client fetches paginated lists and sends the asset and subscription filters to the backend. Employee filters are applied locally to the fetched directory; assigned equipment is fetched with the backend employee filter. Financial values are rendered from the backend, and decimal inputs are sent as strings. The dashboard uses all three dashboard endpoints. Renewals and warranty dates use the backend's IST calculation; client dates are formatted in IST.

Eight pages: `/`, `/employees`, `/assets`, `/assets/new`, `/assets/[id]`, `/subscriptions`, `/subscriptions/new`, `/subscriptions/[id]`. Create/edit employees inline. Asset assignment and subscription renewal actions are on the detail pages.

Build and browser integration are not verified in the generation environment (npm registry unavailable). Run the build and manually test the workflows locally before submission. No mock data or generated screenshots are included.
