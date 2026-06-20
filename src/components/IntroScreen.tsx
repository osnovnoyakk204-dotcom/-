import { useState, useCallback, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface IntroScreenProps {
  onEnter: () => void;
}

export default function IntroScreen({ onEnter }: IntroScreenProps) {
  const [isExiting, setIsExiting] = useState(false);
  const [showContent, setShowContent] = useState(false);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const timer = setTimeout(() => setShowContent(true), 300);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    const smokeParticles: Array<{
      x: number; y: number; radius: number; opacity: number;
      vx: number; vy: number; life: number;
    }> = [];

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (Math.random() > 0.85) {
        smokeParticles.push({
          x: Math.random() * canvas.width,
          y: canvas.height + 50,
          radius: Math.random() * 80 + 40,
          opacity: Math.random() * 0.08 + 0.02,
          vx: (Math.random() - 0.5) * 0.8,
          vy: -(Math.random() * 1.2 + 0.3),
          life: 0,
        });
      }

      for (let i = smokeParticles.length - 1; i >= 0; i--) {
        const p = smokeParticles[i];
        p.x += p.vx;
        p.y += p.vy;
        p.radius += 0.3;
        p.life++;

        const fade = Math.max(0, p.opacity * (1 - p.life / 300));
        const gradient = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.radius);
        gradient.addColorStop(0, `rgba(212, 168, 83, ${fade})`);
        gradient.addColorStop(0.5, `rgba(26, 26, 46, ${fade * 0.5})`);
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');

        ctx.beginPath();
        ctx.fillStyle = gradient;
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fill();

        if (p.life > 300) smokeParticles.splice(i, 1);
      }

      animId = requestAnimationFrame(animate);
    };
    animate();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', resize);
    };
  }, []);

  const handleEnter = useCallback(() => {
    setIsExiting(true);
    setTimeout(onEnter, 1200);
  }, [onEnter]);

  return (
    <AnimatePresence>
      {!isExiting && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center overflow-hidden"
          style={{ backgroundColor: '#050505' }}
          exit={{ opacity: 0 }}
          transition={{ duration: 1.2, ease: 'easeInOut' }}
        >
          <canvas ref={canvasRef} className="absolute inset-0" />

          {/* Film grain overlay */}
          <div
            className="absolute inset-0 opacity-[0.03] pointer-events-none"
            style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.5'/%3E%3C/svg%3E")`,
              animation: 'grain 0.5s steps(1) infinite',
            }}
          />

          {/* Radial vignette */}
          <div
            className="absolute inset-0"
            style={{
              background: 'radial-gradient(ellipse at center, transparent 0%, rgba(0,0,0,0.7) 100%)',
            }}
          />

          {showContent && (
            <motion.div
              className="relative z-10 text-center"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 1.5 }}
            >
              {/* Japanese character */}
              <motion.div
                className="text-[120px] md:text-[200px] font-bold leading-none select-none"
                style={{
                  fontFamily: "'Noto Sans JP', sans-serif",
                  color: 'transparent',
                  WebkitTextStroke: '1px rgba(212, 168, 83, 0.3)',
                }}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 2, ease: 'easeOut' }}
              >
                始
              </motion.div>

              {/* HAJIME text */}
              <motion.h1
                className="text-6xl md:text-8xl lg:text-9xl font-bold tracking-[0.3em] text-gradient-gold"
                style={{ fontFamily: "'Oswald', sans-serif" }}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 1.2, delay: 0.8 }}
              >
                HAJIME
              </motion.h1>

              {/* Subtitle */}
              <motion.p
                className="mt-4 text-sm md:text-base tracking-[0.5em] uppercase"
                style={{ color: 'rgba(212, 168, 83, 0.6)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 1, delay: 1.5 }}
              >
                Records
              </motion.p>

              {/* Decorative line */}
              <motion.div
                className="mx-auto mt-8 h-[1px]"
                style={{ background: 'linear-gradient(90deg, transparent, rgba(212, 168, 83, 0.5), transparent)' }}
                initial={{ width: 0 }}
                animate={{ width: 200 }}
                transition={{ duration: 1.5, delay: 1.8 }}
              />

              {/* Enter button */}
              <motion.button
                onClick={handleEnter}
                className="mt-12 relative group cursor-pointer"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 1, delay: 2.5 }}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {/* Pulse rings */}
                <span
                  className="absolute inset-0 rounded-full border border-[rgba(212,168,83,0.3)]"
                  style={{ animation: 'pulse-ring 2s ease-out infinite' }}
                />
                <span
                  className="absolute inset-0 rounded-full border border-[rgba(212,168,83,0.2)]"
                  style={{ animation: 'pulse-ring 2s ease-out infinite 0.5s' }}
                />

                <span
                  className="relative inline-flex items-center justify-center w-20 h-20 md:w-24 md:h-24 rounded-full border transition-all duration-500"
                  style={{
                    borderColor: 'rgba(212, 168, 83, 0.5)',
                    background: 'rgba(212, 168, 83, 0.05)',
                  }}
                >
                  <svg
                    width="24"
                    height="24"
                    viewBox="0 0 24 24"
                    fill="none"
                    className="ml-1 transition-transform duration-300 group-hover:translate-x-1"
                  >
                    <path
                      d="M8 5L16 12L8 19"
                      stroke="rgba(212, 168, 83, 0.8)"
                      strokeWidth="2"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </span>
              </motion.button>

              <motion.p
                className="mt-6 text-xs tracking-[0.3em] uppercase"
                style={{ color: 'rgba(255,255,255,0.2)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 1, delay: 3 }}
              >
                Войти
              </motion.p>
            </motion.div>
          )}
        </motion.div>
      )}
    </AnimatePresence>
  );
}
