import { useRef } from 'react';
import { motion, useScroll, useTransform } from 'framer-motion';

export default function HeroSection() {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ['start start', 'end start'],
  });

  const y = useTransform(scrollYProgress, [0, 1], [0, 200]);
  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0]);
  const scale = useTransform(scrollYProgress, [0, 1], [1, 1.1]);

  return (
    <section
      id="hero"
      ref={ref}
      className="relative min-h-screen flex items-center justify-center overflow-hidden"
    >
      {/* Background with parallax */}
      <motion.div
        className="absolute inset-0"
        style={{
          y,
          scale,
          background: `
            radial-gradient(ellipse at 50% 30%, rgba(212, 168, 83, 0.08) 0%, transparent 60%),
            radial-gradient(ellipse at 20% 80%, rgba(26, 26, 46, 0.5) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 80%, rgba(26, 26, 46, 0.3) 0%, transparent 50%),
            linear-gradient(180deg, #050505 0%, #0a0a0a 100%)
          `,
        }}
      />

      {/* Large background kanji */}
      <motion.div
        className="absolute inset-0 flex items-center justify-center pointer-events-none select-none"
        style={{ y: useTransform(scrollYProgress, [0, 1], [0, 100]), opacity }}
      >
        <span
          className="text-[300px] md:text-[500px] lg:text-[700px] font-bold leading-none"
          style={{
            fontFamily: "'Noto Sans JP', sans-serif",
            color: 'transparent',
            WebkitTextStroke: '1px rgba(212, 168, 83, 0.04)',
          }}
        >
          始
        </span>
      </motion.div>

      <motion.div className="relative z-10 text-center px-4" style={{ opacity }}>
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.2, delay: 0.3 }}
        >
          <p
            className="text-sm md:text-base tracking-[0.5em] uppercase mb-6"
            style={{ color: 'rgba(212, 168, 83, 0.6)' }}
          >
            С 2014 года
          </p>
        </motion.div>

        <motion.h1
          className="text-5xl md:text-7xl lg:text-9xl font-bold tracking-[0.2em] text-gradient-gold"
          style={{ fontFamily: "'Oswald', sans-serif" }}
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 0.6 }}
        >
          HAJIME
        </motion.h1>

        <motion.h2
          className="text-2xl md:text-4xl lg:text-5xl font-light tracking-[0.15em] mt-4"
          style={{ color: 'rgba(255, 255, 255, 0.7)', fontFamily: "'Oswald', sans-serif" }}
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 0.9 }}
        >
          RECORDS
        </motion.h2>

        <motion.div
          className="mx-auto mt-8 h-[1px]"
          style={{
            background: 'linear-gradient(90deg, transparent, rgba(212, 168, 83, 0.4), transparent)',
          }}
          initial={{ width: 0 }}
          animate={{ width: 300 }}
          transition={{ duration: 1.5, delay: 1.2 }}
        />

        <motion.p
          className="mt-8 text-base md:text-lg max-w-2xl mx-auto leading-relaxed"
          style={{ color: 'rgba(255, 255, 255, 0.5)' }}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 1.5 }}
        >
          Музыка, которая объединяет миллионы.
          <br />
          MiyaGi & Эндшпиль и команда Hajime.
        </motion.p>

        {/* Scroll indicator */}
        <motion.div
          className="mt-16"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 2 }}
        >
          <motion.div
            animate={{ y: [0, 10, 0] }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
            className="flex flex-col items-center"
          >
            <span
              className="text-xs tracking-[0.3em] uppercase mb-4"
              style={{ color: 'rgba(255,255,255,0.2)' }}
            >
              Листай вниз
            </span>
            <svg
              width="20"
              height="30"
              viewBox="0 0 20 30"
              fill="none"
              className="opacity-30"
            >
              <rect
                x="1"
                y="1"
                width="18"
                height="28"
                rx="9"
                stroke="rgba(212, 168, 83, 0.5)"
                strokeWidth="1"
              />
              <motion.circle
                cx="10"
                cy="10"
                r="3"
                fill="rgba(212, 168, 83, 0.6)"
                animate={{ cy: [8, 18, 8] }}
                transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
              />
            </svg>
          </motion.div>
        </motion.div>
      </motion.div>
    </section>
  );
}
