import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { V2_ON } from './v2/flag.ts'

async function bootstrap() {
  if (import.meta.env.VITE_USE_MOCKS === "true") {
    const { worker } = await import("./api/mocks/browser");
    await worker.start();
  }

  // ?v2 opens the v2 preview (chapter menu and intro pages). Without it the app is unchanged.
  const Root = V2_ON ? (await import('./v2/V2App.tsx')).V2App : App

  createRoot(document.getElementById('root')!).render(
    <StrictMode>
      <Root />
    </StrictMode>,
  )
}

void bootstrap();
