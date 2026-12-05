import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Sidebar } from './components/Layout/Sidebar';
import { Header } from './components/Layout/Header';
import { OverviewPage } from './pages/OverviewPage';
import { MonitorPage } from './pages/MonitorPage';
import { ThreatDetectionPage } from './pages/ThreatDetectionPage';
import { AlertInvestigationPage } from './pages/AlertInvestigationPage';
import { AIAnalystPage } from './pages/AIAnalystPage';
import { KnowledgeBasePage } from './pages/KnowledgeBasePage';
import { ModelEvaluationPage } from './pages/ModelEvaluationPage';
import { SettingsPage } from './pages/SettingsPage';
import { useWebSocket } from './hooks/useWebSocket';
import { api } from './lib/api';
import { AppMode } from './types';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      staleTime: 5000,
    },
  },
});

function DashboardLayout() {
  const { status, isPaused, togglePause } = useWebSocket();
  const [appMode, setAppMode] = useState<AppMode>('live');

  useEffect(() => {
    api.getHealth()
      .then((h: any) => {
        if (h?.mode) setAppMode(h.mode as AppMode);
      })
      .catch(() => {});
  }, []);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#080c14] text-slate-100 font-sans">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          mode={appMode}
          wsStatus={status}
          isPaused={isPaused}
          onTogglePause={togglePause}
        />
        <main className="flex-1 overflow-hidden flex flex-col">
          <Routes>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/monitor" element={<MonitorPage />} />
            <Route path="/threats" element={<ThreatDetectionPage />} />
            <Route path="/alerts" element={<AlertInvestigationPage />} />
            <Route path="/analyst" element={<AIAnalystPage />} />
            <Route path="/knowledge" element={<KnowledgeBasePage />} />
            <Route path="/evaluation" element={<ModelEvaluationPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <DashboardLayout />
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;

