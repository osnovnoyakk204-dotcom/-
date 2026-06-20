import { useRef } from 'react';
import { motion, useInView } from 'framer-motion';
import { historyEvents } from '../data/history';

function TimelineItem({ event, index }: { event: typeof historyEvents[0]; index: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true, margin: '-100px' });
  const isLeft = index % 2 === 0;

  return (
    <div ref={ref} className="relative flex items-center mb-16 md:mb-24">
      {/* Timeline dot */}
      <div className="absolute left-4 md:left-1/2 md:-translate-x-1/2 z-10">
        <motion.div
          className="w-4 h-4 rounded-full border-2"
          style={{
            borderColor: event.highlight ? '#d4a853' : 'rgba(212, 168, 83, 0.3)',
            backgroundColor: event.highlight ? 'rgba(212, 168, 83, 0.3)' : 'transparent',
            boxShadow: event.highlight ? '0 0 20px rgba(212, 168, 83, 0.3)' : 'none',
          }}
          initial={{ scale: 0 }}
          animate={isInView ? { scale: 1 } : { scale: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        />
      </div>

      {/* Content */}
      <motion.div
        className={`ml-12 md:ml-0 md:w-[45%] ${isLeft ? 'md:mr-auto md:pr-12 md:text-right' : 'md:ml-auto md:pl-12'}`}
        initial={{ opacity: 0, x: isLeft ? -50 : 50 }}
        animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: isLeft ? -50 : 50 }}
        transition={{ duration: 0.8, delay: 0.3 }}
      >
        <div
          className="glass-card rounded-2xl p-6 md:p-8 border-glow transition-all duration-500 hover:border-[rgba(212,168,83,0.2)]"
        >
          <span
            className="text-3xl md:text-4xl font-bold text-gradient-gold block mb-3"
            style={{ fontFamily: "'Oswald', sans-serif" }}
          >
            {event.year}
          </span>
          <h3
            className="text-xl md:text-2xl font-semibold mb-3"
            style={{ color: 'rgba(255, 255, 255, 0.9)' }}
          >
            {event.title}
          </h3>
          <p
            className="text-sm md:text-base leading-relaxed"
            style={{ color: 'rgba(255, 255, 255, 0.5)' }}
          >
            {event.description}
          </p>
        </div>
      </motion.div>
    </div>
  );
}

export default function HistorySection() {
  const titleRef = useRef<HTMLDivElement>(null);
  const titleInView = useInView(titleRef, { once: true, margin: '-100px' });

  return (
    <section id="history" className="relative section-padding overflow-hidden">
      {/* Background */}
      <div
        className="absolute inset-0"
        style={{
          background: `
            radial-gradient(ellipse at 30% 20%, rgba(212, 168, 83, 0.03) 0%, transparent 50%),
            radial-gradient(ellipse at 70% 80%, rgba(26, 26, 46, 0.3) 0%, transparent 50%)
          `,
        }}
      />

      <div className="relative z-10 max-w-6xl mx-auto">
        {/* Section title */}
        <div ref={titleRef} className="text-center mb-20 md:mb-32">
          <motion.span
            className="text-sm tracking-[0.5em] uppercase block mb-4"
            style={{ color: 'rgba(212, 168, 83, 0.6)' }}
            initial={{ opacity: 0, y: 20 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8 }}
          >
            Наш путь
          </motion.span>
          <motion.h2
            className="text-4xl md:text-6xl lg:text-7xl font-bold tracking-[0.1em] text-gradient-gold"
            style={{ fontFamily: "'Oswald', sans-serif" }}
            initial={{ opacity: 0, y: 30 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            ИСТОРИЯ
          </motion.h2>
          <motion.div
            className="mx-auto mt-6 h-[1px]"
            style={{
              background: 'linear-gradient(90deg, transparent, rgba(212, 168, 83, 0.4), transparent)',
            }}
            initial={{ width: 0 }}
            animate={titleInView ? { width: 200 } : { width: 0 }}
            transition={{ duration: 1, delay: 0.4 }}
          />
        </div>

        {/* Timeline */}
        <div className="relative">
          {/* Timeline line */}
          <div
            className="absolute left-[22px] md:left-1/2 md:-translate-x-[0.5px] top-0 bottom-0 w-[1px]"
            style={{
              background: 'linear-gradient(180deg, transparent, rgba(212, 168, 83, 0.2) 10%, rgba(212, 168, 83, 0.2) 90%, transparent)',
            }}
          />

          {historyEvents.map((event, index) => (
            <TimelineItem key={event.year} event={event} index={index} />
          ))}
        </div>
      </div>
    </section>
  );
}
