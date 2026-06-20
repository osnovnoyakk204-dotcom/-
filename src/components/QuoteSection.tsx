import { useRef } from 'react';
import { motion, useInView, useScroll, useTransform } from 'framer-motion';

export default function QuoteSection() {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true, margin: '-100px' });
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ['start end', 'end start'],
  });

  const bgY = useTransform(scrollYProgress, [0, 1], ['-20%', '20%']);

  return (
    <section ref={ref} className="relative py-32 md:py-48 overflow-hidden">
      {/* Parallax background */}
      <motion.div
        className="absolute inset-0"
        style={{
          y: bgY,
          background: `
            radial-gradient(ellipse at 50% 50%, rgba(212, 168, 83, 0.06) 0%, transparent 60%),
            linear-gradient(180deg, rgba(10,10,10,1) 0%, rgba(5,5,5,0.95) 50%, rgba(10,10,10,1) 100%)
          `,
        }}
      />

      {/* Large quote marks */}
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
        <span
          className="text-[200px] md:text-[400px] font-serif leading-none select-none"
          style={{ color: 'rgba(212, 168, 83, 0.03)' }}
        >
          "
        </span>
      </div>

      <div className="relative z-10 max-w-4xl mx-auto px-6 text-center">
        <motion.blockquote
          className="text-2xl md:text-4xl lg:text-5xl font-light italic leading-snug"
          style={{ color: 'rgba(255, 255, 255, 0.8)', fontFamily: "'Oswald', sans-serif" }}
          initial={{ opacity: 0, y: 40 }}
          animate={isInView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 1.2 }}
        >
          «Мы делаем музыку для души.
          <br />
          <span className="text-gradient-gold">Hajime</span> — это семья,
          <br />
          это начало чего-то великого»
        </motion.blockquote>

        <motion.div
          className="mx-auto mt-10 h-[1px]"
          style={{
            background: 'linear-gradient(90deg, transparent, rgba(212, 168, 83, 0.3), transparent)',
          }}
          initial={{ width: 0 }}
          animate={isInView ? { width: 100 } : { width: 0 }}
          transition={{ duration: 1, delay: 0.8 }}
        />

        <motion.p
          className="mt-6 text-sm tracking-[0.3em] uppercase"
          style={{ color: 'rgba(212, 168, 83, 0.5)' }}
          initial={{ opacity: 0 }}
          animate={isInView ? { opacity: 1 } : {}}
          transition={{ duration: 0.8, delay: 1.2 }}
        >
          MiyaGi
        </motion.p>
      </div>
    </section>
  );
}
