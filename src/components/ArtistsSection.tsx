import { useRef } from 'react';
import { motion, useInView } from 'framer-motion';
import { artists } from '../data/artists';
import type { Artist } from '../data/artists';

function ArtistCard({ artist, index }: { artist: Artist; index: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true, margin: '-50px' });

  return (
    <motion.div
      ref={ref}
      className="group relative"
      initial={{ opacity: 0, y: 60 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8, delay: index * 0.15 }}
    >
      <div className="glass-card rounded-2xl overflow-hidden border-glow transition-all duration-500 hover:border-[rgba(212,168,83,0.3)] hover:shadow-[0_0_30px_rgba(212,168,83,0.1)]">
        {/* Image */}
        <div className="relative aspect-square overflow-hidden">
          <img
            src={artist.image}
            alt={artist.name}
            className="w-full h-full object-cover transition-all duration-700 group-hover:scale-110 group-hover:brightness-75"
          />
          {/* Overlay gradient */}
          <div
            className="absolute inset-0 opacity-60 group-hover:opacity-80 transition-opacity duration-500"
            style={{
              background: 'linear-gradient(0deg, rgba(10,10,10,1) 0%, rgba(10,10,10,0.3) 50%, transparent 100%)',
            }}
          />

          {/* Gold accent line */}
          <motion.div
            className="absolute bottom-0 left-0 right-0 h-[2px]"
            style={{ background: 'linear-gradient(90deg, transparent, #d4a853, transparent)' }}
            initial={{ scaleX: 0 }}
            whileInView={{ scaleX: 1 }}
            transition={{ duration: 0.8, delay: 0.5 }}
          />

          {/* Year badge */}
          <div
            className="absolute top-4 right-4 px-3 py-1 rounded-full text-xs tracking-wider"
            style={{
              background: 'rgba(212, 168, 83, 0.15)',
              border: '1px solid rgba(212, 168, 83, 0.3)',
              color: '#d4a853',
            }}
          >
            {artist.year}
          </div>

          {/* Name overlay on image */}
          <div className="absolute bottom-4 left-4 right-4">
            <h3
              className="text-2xl md:text-3xl font-bold tracking-wider text-gradient-gold"
              style={{ fontFamily: "'Oswald', sans-serif" }}
            >
              {artist.name}
            </h3>
            <p
              className="text-xs tracking-[0.2em] uppercase mt-1"
              style={{ color: 'rgba(212, 168, 83, 0.6)' }}
            >
              {artist.role}
            </p>
          </div>
        </div>

        {/* Info */}
        <div className="p-5 md:p-6">
          <p
            className="text-sm leading-relaxed"
            style={{ color: 'rgba(255, 255, 255, 0.5)' }}
          >
            {artist.bio}
          </p>
          {artist.realName !== artist.name && (
            <p
              className="mt-3 text-xs tracking-wider"
              style={{ color: 'rgba(212, 168, 83, 0.4)' }}
            >
              {artist.realName}
            </p>
          )}
        </div>
      </div>
    </motion.div>
  );
}

export default function ArtistsSection() {
  const titleRef = useRef<HTMLDivElement>(null);
  const titleInView = useInView(titleRef, { once: true, margin: '-100px' });

  return (
    <section id="artists" className="relative section-padding overflow-hidden">
      {/* Background */}
      <div
        className="absolute inset-0"
        style={{
          background: `
            radial-gradient(ellipse at 70% 30%, rgba(212, 168, 83, 0.04) 0%, transparent 50%),
            radial-gradient(ellipse at 30% 70%, rgba(26, 26, 46, 0.3) 0%, transparent 50%),
            linear-gradient(180deg, rgba(5,5,5,0) 0%, rgba(10,10,10,1) 100%)
          `,
        }}
      />

      <div className="relative z-10 max-w-7xl mx-auto">
        {/* Section title */}
        <div ref={titleRef} className="text-center mb-16 md:mb-24">
          <motion.span
            className="text-sm tracking-[0.5em] uppercase block mb-4"
            style={{ color: 'rgba(212, 168, 83, 0.6)' }}
            initial={{ opacity: 0, y: 20 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8 }}
          >
            Команда
          </motion.span>
          <motion.h2
            className="text-4xl md:text-6xl lg:text-7xl font-bold tracking-[0.1em] text-gradient-gold"
            style={{ fontFamily: "'Oswald', sans-serif" }}
            initial={{ opacity: 0, y: 30 }}
            animate={titleInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            АРТИСТЫ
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

        {/* Artists grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 md:gap-8">
          {artists.map((artist, index) => (
            <ArtistCard key={artist.id} artist={artist} index={index} />
          ))}
        </div>
      </div>
    </section>
  );
}
