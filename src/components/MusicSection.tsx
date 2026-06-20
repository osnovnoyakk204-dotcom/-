import { useRef } from 'react';
import { motion, useInView } from 'framer-motion';

interface Track {
  title: string;
  artist: string;
  year: string;
  plays: string;
}

const tracks: Track[] = [
  { title: 'I Got Love', artist: 'MiyaGi & Эндшпиль', year: '2017', plays: '500M+' },
  { title: 'Капитан', artist: 'MiyaGi & Эндшпиль', year: '2016', plays: '400M+' },
  { title: 'Бада-Бум', artist: 'MiyaGi & Эндшпиль', year: '2017', plays: '350M+' },
  { title: 'Половина моя', artist: 'MiyaGi & Эндшпиль', year: '2018', plays: '300M+' },
  { title: 'Kosandra', artist: 'MiyaGi & Эндшпиль', year: '2020', plays: '450M+' },
  { title: 'Minor', artist: 'MiyaGi', year: '2018', plays: '250M+' },
  { title: 'Дуэт', artist: 'MiyaGi & Эндшпиль', year: '2019', plays: '200M+' },
  { title: 'Колибри', artist: 'MiyaGi & Эндшпиль feat. TumaniYO', year: '2018', plays: '180M+' },
];

function TrackRow({ track, index }: { track: Track; index: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true, margin: '-30px' });

  return (
    <motion.div
      ref={ref}
      className="group flex items-center gap-4 md:gap-6 px-4 md:px-6 py-4 rounded-xl transition-all duration-300 hover:bg-[rgba(212,168,83,0.05)] cursor-pointer"
      style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}
      initial={{ opacity: 0, x: -30 }}
      animate={isInView ? { opacity: 1, x: 0 } : {}}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      whileHover={{ x: 5 }}
    >
      {/* Number */}
      <span
        className="text-sm md:text-base w-8 text-center font-mono"
        style={{ color: 'rgba(212, 168, 83, 0.4)' }}
      >
        {String(index + 1).padStart(2, '0')}
      </span>

      {/* Play icon (appears on hover) */}
      <div className="w-8 h-8 flex items-center justify-center">
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="rgba(212, 168, 83, 0.6)"
          className="opacity-0 group-hover:opacity-100 transition-opacity duration-300"
        >
          <path d="M8 5v14l11-7z" />
        </svg>
      </div>

      {/* Track info */}
      <div className="flex-1 min-w-0">
        <h4 className="text-sm md:text-base font-medium truncate" style={{ color: 'rgba(255,255,255,0.9)' }}>
          {track.title}
        </h4>
        <p className="text-xs md:text-sm truncate" style={{ color: 'rgba(255,255,255,0.4)' }}>
          {track.artist}
        </p>
      </div>

      {/* Year */}
      <span
        className="hidden md:block text-sm"
        style={{ color: 'rgba(255,255,255,0.3)' }}
      >
        {track.year}
      </span>

      {/* Plays */}
      <span
        className="text-xs md:text-sm font-mono"
        style={{ color: 'rgba(212, 168, 83, 0.5)' }}
      >
        {track.plays}
      </span>

      {/* Equalizer bars animation */}
      <div className="flex items-end gap-[2px] h-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
        {[1, 2, 3].map((i) => (
          <motion.div
            key={i}
            className="w-[3px] rounded-full"
            style={{ backgroundColor: 'rgba(212, 168, 83, 0.6)' }}
            animate={{ height: ['4px', '16px', '8px', '14px', '4px'] }}
            transition={{
              duration: 1,
              repeat: Infinity,
              delay: i * 0.15,
              ease: 'easeInOut',
            }}
          />
        ))}
      </div>
    </motion.div>
  );
}

export default function MusicSection() {
  const titleRef = useRef<HTMLDivElement>(null);
  const titleInView = useInView(titleRef, { once: true, margin: '-100px' });

  return (
    <section id="music" className="relative section-padding overflow-hidden">
      <div
        className="absolute inset-0"
        style={{
          background: `
            radial-gradient(ellipse at 50% 50%, rgba(212, 168, 83, 0.03) 0%, transparent 60%),
            linear-gradient(180deg, rgba(10,10,10,1) 0%, rgba(5,5,5,1) 100%)
          `,
        }}
      />

      <div className="relative z-10 max-w-4xl mx-auto">
        {/* Section title */}
        <div ref={titleRef} className="text-center mb-16 md:mb-24">
          <motion.span
            className="text-sm tracking-[0.5em] uppercase block mb-4"
            style={{ color: 'rgba(212, 168, 83, 0.6)' }}
            initial={{ opacity: 0, y: 20 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8 }}
          >
            Треки
          </motion.span>
          <motion.h2
            className="text-4xl md:text-6xl lg:text-7xl font-bold tracking-[0.1em] text-gradient-gold"
            style={{ fontFamily: "'Oswald', sans-serif" }}
            initial={{ opacity: 0, y: 30 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            МУЗЫКА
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
          <motion.p
            className="mt-6 text-sm md:text-base"
            style={{ color: 'rgba(255,255,255,0.4)' }}
            initial={{ opacity: 0 }}
            animate={titleInView ? { opacity: 1 } : {}}
            transition={{ duration: 0.8, delay: 0.6 }}
          >
            Хиты, покорившие миллионы сердец
          </motion.p>
        </div>

        {/* Tracks list */}
        <div className="glass-card rounded-2xl border-glow overflow-hidden">
          {/* Header */}
          <div
            className="flex items-center gap-4 md:gap-6 px-4 md:px-6 py-3 text-xs tracking-wider uppercase"
            style={{
              color: 'rgba(255,255,255,0.3)',
              borderBottom: '1px solid rgba(212, 168, 83, 0.1)',
            }}
          >
            <span className="w-8 text-center">#</span>
            <span className="w-8" />
            <span className="flex-1">Название</span>
            <span className="hidden md:block">Год</span>
            <span className="ml-4">Прослушивания</span>
            <span className="w-8" />
          </div>

          {tracks.map((track, index) => (
            <TrackRow key={track.title} track={track} index={index} />
          ))}
        </div>
      </div>
    </section>
  );
}
