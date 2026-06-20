import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 50);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const links = [
    { label: 'Главная', href: '#hero' },
    { label: 'История', href: '#history' },
    { label: 'Артисты', href: '#artists' },
    { label: 'Музыка', href: '#music' },
  ];

  return (
    <motion.nav
      className="fixed top-0 left-0 right-0 z-40 transition-all duration-500"
      style={{
        background: scrolled ? 'rgba(5, 5, 5, 0.9)' : 'transparent',
        backdropFilter: scrolled ? 'blur(20px)' : 'none',
        borderBottom: scrolled ? '1px solid rgba(212, 168, 83, 0.1)' : '1px solid transparent',
      }}
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.8, delay: 0.5 }}
    >
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <a href="#hero" className="flex items-center gap-3 group">
          <span
            className="text-2xl"
            style={{ fontFamily: "'Noto Sans JP', sans-serif", color: 'rgba(212, 168, 83, 0.8)' }}
          >
            始
          </span>
          <span
            className="text-lg tracking-[0.2em] font-semibold text-gradient-gold"
            style={{ fontFamily: "'Oswald', sans-serif" }}
          >
            HAJIME
          </span>
        </a>

        {/* Desktop links */}
        <div className="hidden md:flex items-center gap-8">
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="text-sm tracking-[0.15em] uppercase transition-colors duration-300 hover:text-[#d4a853]"
              style={{ color: 'rgba(255, 255, 255, 0.6)' }}
            >
              {link.label}
            </a>
          ))}
        </div>

        {/* Mobile menu button */}
        <button
          className="md:hidden flex flex-col gap-1.5 cursor-pointer"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          <span
            className="block w-6 h-[1.5px] transition-all duration-300"
            style={{
              backgroundColor: '#d4a853',
              transform: menuOpen ? 'rotate(45deg) translateY(4.5px)' : 'none',
            }}
          />
          <span
            className="block w-6 h-[1.5px] transition-all duration-300"
            style={{
              backgroundColor: '#d4a853',
              opacity: menuOpen ? 0 : 1,
            }}
          />
          <span
            className="block w-6 h-[1.5px] transition-all duration-300"
            style={{
              backgroundColor: '#d4a853',
              transform: menuOpen ? 'rotate(-45deg) translateY(-4.5px)' : 'none',
            }}
          />
        </button>
      </div>

      {/* Mobile menu */}
      {menuOpen && (
        <motion.div
          className="md:hidden px-6 pb-6"
          style={{ background: 'rgba(5, 5, 5, 0.95)', backdropFilter: 'blur(20px)' }}
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          transition={{ duration: 0.3 }}
        >
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              onClick={() => setMenuOpen(false)}
              className="block py-3 text-sm tracking-[0.15em] uppercase transition-colors duration-300 hover:text-[#d4a853]"
              style={{ color: 'rgba(255, 255, 255, 0.6)' }}
            >
              {link.label}
            </a>
          ))}
        </motion.div>
      )}
    </motion.nav>
  );
}
