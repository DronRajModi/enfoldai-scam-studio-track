import { useEffect, useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Navbar } from "./components/Navbar";
import { Sidebar } from "./components/Sidebar";
import { CampaignResults } from "./pages/CampaignResults";
import { CreateCampaign } from "./pages/CreateCampaign";
import { Dashboard } from "./pages/Dashboard";
import { Gallery } from "./pages/Gallery";
import { SafetyAbout } from "./pages/SafetyAbout";
import { fetchHealth } from "./services/api";

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [geminiConfigured, setGeminiConfigured] = useState(false);

  useEffect(() => {
    fetchHealth()
      .then((h) => setGeminiConfigured(h.gemini_configured))
      .catch(() => {});
  }, []);

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-[#070B14] text-slate-100 flex flex-col">
        <Navbar
          onMenuToggle={() => setSidebarOpen((p) => !p)}
          geminiConfigured={geminiConfigured}
        />
        <div className="flex flex-1">
          <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
          <main className="flex-1 px-4 py-6 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/create" element={<CreateCampaign />} />
              <Route path="/campaigns" element={<CampaignResults />} />
              <Route path="/campaigns/:id" element={<CampaignResults />} />
              <Route path="/samples" element={<Gallery />} />
              <Route path="/safety" element={<SafetyAbout />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  );
}
