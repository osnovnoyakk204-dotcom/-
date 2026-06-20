import { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import IntroScreen from './components/IntroScreen';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import HistorySection from './components/HistorySection';
import ArtistsSection from './components/ArtistsSection';
import MusicSection from './components/MusicSection';
import QuoteSection from './components/QuoteSection';
import Footer from './components/Footer';
import Particles from './components/Particles';
import FloatingLogo from './components/FloatingLogo';
import MusicPlayer from './components/MusicPlayer';

export default function App() {
  const [showIntro, setShowIntro] = useState(true);
  const [showMain, setShowMain] = useState(false);

  const handleEnter = () => {
    setShowIntro(false);
    setTimeout(() => setShowMain(true), 200);
  };

  return (
    <>
      <AnimatePresence mode="wait">
        {showIntro && <IntroScreen onEnter={handleEnter} />}
      </AnimatePresence>

      {showMain && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1.5 }}
        >
          <Particles />
          <FloatingLogo />
          <MusicPlayer />
          <Navbar />
          <main>
            <HeroSection />
            <HistorySection />
            <QuoteSection />
            <ArtistsSection />
            <MusicSection />
          </main>
          <Footer />
        </motion.div>
      )}
    </>
  );
}
