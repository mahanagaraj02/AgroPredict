import React, { useState, useEffect } from 'react'; // ⭐ useEffect added
import ChatBot from './components/ChatBot';
import Navbar from './components/Navbar';
import WeatherCard from './components/WeatherCard';
import DiseaseCard from './components/DiseaseCard';
import DisasterCard from './components/DisasterCard';
import SplashScreen from './components/SplashScreen'; // ⭐ NEW
import DiseaseVideos from './components/DiseaseVideos';
import BuySeeds from './components/BuySeeds';

export default function App() {

  // ⭐ Splash state
  const [showSplash, setShowSplash] = useState(true);

  // ✅ Existing chatbot state (UNCHANGED)
  const [chatOpen, setChatOpen] = useState(false);
  const [showBuySeeds, setShowBuySeeds] = useState(false);

  // ⭐ Splash timer
  useEffect(() => {
    const timer = setTimeout(() => {
      setShowSplash(false);
    }, 3000); // ⏱ seconds

    return () => clearTimeout(timer);
  }, []);

  // ⭐ Show splash first
  if (showSplash) {
    return <SplashScreen />;
  }

  if (showBuySeeds) {
    return <BuySeeds />;
  }

  // ✅ MAIN UI — EXACT SAME CODE
  return (
    <div className="min-h-screen app-bg fade-bg p-6">

      <div className="max-w-6xl mx-auto bg-transparent">
        <Navbar setShowBuySeeds={setShowBuySeeds} />

        {/* <main className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6 items-stretch"> */}
        <main className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6 items-start">

          <WeatherCard />
          <div>
            <DiseaseCard />
            <DiseaseVideos />
          </div>
          <DisasterCard />
        </main>

        {/* ✅ Floating chat button */}
        <button
          onClick={() => setChatOpen(true)}
          className="fixed bottom-6 right-6 bg-green-600 p-4 rounded-full shadow-lg flex items-center justify-center"
        >
          <img
            src="/ai_assistant_icon.png"
            alt="Chat"
            className="w-6 h-6"
          />
        </button>

        {/* ✅ Chatbot popup */}
        <ChatBot
          open={chatOpen}
          onClose={() => setChatOpen(false)}
        />

      </div>
    </div>
  );
}
