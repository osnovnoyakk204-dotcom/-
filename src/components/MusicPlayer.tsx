import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface PlayerTrack {
  title: string;
  artist: string;
  youtubeId: string;
  duration: string;
}

const playerTracks: PlayerTrack[] = [
  { title: 'I Got Love', artist: 'MiyaGi & Эндшпиль', youtubeId: 'r4MFqY4pJ_0', duration: '4:23' },
  { title: 'Капитан', artist: 'MiyaGi & Эндшпиль', youtubeId: 'D7XvUVqYuqI', duration: '3:47' },
  { title: 'Бада-Бум', artist: 'MiyaGi & Эндшпиль', youtubeId: 'k-ePqzVRJgQ', duration: '3:31' },
  { title: 'Половина моя', artist: 'MiyaGi & Эндшпиль', youtubeId: 'ELRR1RqKLik', duration: '3:52' },
  { title: 'Kosandra', artist: 'MiyaGi & Эндшпиль', youtubeId: 'TUAjWXmRF7c', duration: '3:45' },
  { title: 'Minor', artist: 'MiyaGi', youtubeId: 'yRQsRa7IQMY', duration: '4:01' },
  { title: 'Дуэт', artist: 'MiyaGi & Эндшпиль', youtubeId: 'dBEEFT7lmk8', duration: '3:38' },
  { title: 'Колибри', artist: 'MiyaGi & Эндшпиль ft. TumaniYO', youtubeId: 'c-dvQmPhJR0', duration: '3:55' },
  { title: 'Там ревели горы', artist: 'MiyaGi & Эндшпиль', youtubeId: 'qnkMmKj0twY', duration: '4:12' },
  { title: 'Самая', artist: 'MiyaGi & Эндшпиль', youtubeId: '4-0H7rPkfbA', duration: '3:30' },
];

export default function MusicPlayer() {
  const [isOpen, setIsOpen] = useState(false);
  const [currentTrack, setCurrentTrack] = useState<number | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const playerContainerRef = useRef<HTMLDivElement>(null);

  const togglePanel = useCallback(() => {
    setIsOpen((prev) => !prev);
  }, []);

  const playTrack = useCallback((index: number) => {
    setCurrentTrack(index);
    setIsPlaying(true);
  }, []);

  const togglePlayPause = useCallback(() => {
    if (currentTrack === null) return;
    const iframe = iframeRef.current;
    if (!iframe?.contentWindow) return;

    if (isPlaying) {
      iframe.contentWindow.postMessage('{"event":"command","func":"pauseVideo","args":""}', '*');
    } else {
      iframe.contentWindow.postMessage('{"event":"command","func":"playVideo","args":""}', '*');
    }
    setIsPlaying(!isPlaying);
  }, [currentTrack, isPlaying]);

  const playNext = useCallback(() => {
    if (currentTrack === null) return;
    const next = (currentTrack + 1) % playerTracks.length;
    playTrack(next);
  }, [currentTrack, playTrack]);

  const playPrev = useCallback(() => {
    if (currentTrack === null) return;
    const prev = (currentTrack - 1 + playerTracks.length) % playerTracks.length;
    playTrack(prev);
  }, [currentTrack, playTrack]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (playerContainerRef.current && !playerContainerRef.current.contains(e.target as Node)) {
        // Don't close on outside click if playing
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div ref={playerContainerRef} className="fixed z-50" style={{ bottom: '20px', right: '20px' }}>
      {/* Hidden YouTube iframe for audio playback */}
      {currentTrack !== null && (
        <iframe
          ref={iframeRef}
          src={`https://www.youtube.com/embed/${playerTracks[currentTrack].youtubeId}?autoplay=1&enablejsapi=1&origin=${window.location.origin}`}
          allow="autoplay; encrypted-media"
          className="absolute"
          style={{ width: 1, height: 1, opacity: 0, pointerEvents: 'none' }}
          title="Music Player"
        />
      )}

      {/* Toggle button */}
      <motion.button
        onClick={togglePanel}
        className="absolute bottom-0 right-0 w-14 h-14 rounded-full flex items-center justify-center cursor-pointer z-50"
        style={{
          background: 'linear-gradient(135deg, rgba(212, 168, 83, 0.9), rgba(180, 140, 60, 0.9))',
          boxShadow: '0 4px 20px rgba(212, 168, 83, 0.4)',
        }}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="#0a0a0a">
          {isOpen ? (
            <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" />
          ) : (
            <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
          )}
        </svg>
      </motion.button>

      {/* Panel */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            className="absolute bottom-16 right-0 rounded-2xl overflow-hidden"
            style={{
              width: '340px',
              maxHeight: '520px',
              background: 'rgba(10, 10, 10, 0.95)',
              backdropFilter: 'blur(30px)',
              border: '1px solid rgba(212, 168, 83, 0.15)',
              boxShadow: '0 10px 40px rgba(0,0,0,0.8), 0 0 20px rgba(212,168,83,0.1)',
            }}
            initial={{ opacity: 0, y: 20, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.9 }}
            transition={{ duration: 0.3 }}
          >
            {/* Header */}
            <div
              className="px-5 py-4"
              style={{ borderBottom: '1px solid rgba(212, 168, 83, 0.1)' }}
            >
              <div className="flex items-center gap-3">
                <span
                  className="text-xl"
                  style={{ fontFamily: "'Noto Sans JP', sans-serif", color: 'rgba(212, 168, 83, 0.8)' }}
                >
                  始
                </span>
                <div>
                  <h3
                    className="text-sm font-semibold tracking-wider text-gradient-gold"
                    style={{ fontFamily: "'Oswald', sans-serif" }}
                  >
                    HAJIME PLAYER
                  </h3>
                  <p className="text-[10px]" style={{ color: 'rgba(255,255,255,0.4)' }}>
                    MiyaGi & Andy Panda
                  </p>
                </div>
              </div>
            </div>

            {/* Now playing bar */}
            {currentTrack !== null && (
              <div
                className="px-5 py-3 flex items-center gap-3"
                style={{
                  background: 'rgba(212, 168, 83, 0.05)',
                  borderBottom: '1px solid rgba(212, 168, 83, 0.08)',
                }}
              >
                {/* Equalizer animation */}
                <div className="flex items-end gap-[2px] h-4 w-5 shrink-0">
                  {isPlaying && [1, 2, 3].map((i) => (
                    <motion.div
                      key={i}
                      className="w-[3px] rounded-full"
                      style={{ backgroundColor: '#d4a853' }}
                      animate={{ height: ['4px', '14px', '6px', '12px', '4px'] }}
                      transition={{ duration: 0.8, repeat: Infinity, delay: i * 0.12 }}
                    />
                  ))}
                  {!isPlaying && [1, 2, 3].map((i) => (
                    <div
                      key={i}
                      className="w-[3px] h-1 rounded-full"
                      style={{ backgroundColor: 'rgba(212, 168, 83, 0.4)' }}
                    />
                  ))}
                </div>

                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium truncate" style={{ color: 'rgba(255,255,255,0.9)' }}>
                    {playerTracks[currentTrack].title}
                  </p>
                  <p className="text-[10px] truncate" style={{ color: 'rgba(255,255,255,0.4)' }}>
                    {playerTracks[currentTrack].artist}
                  </p>
                </div>

                {/* Controls */}
                <div className="flex items-center gap-2">
                  <button onClick={playPrev} className="cursor-pointer p-1 hover:opacity-80 transition-opacity">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="rgba(212, 168, 83, 0.7)">
                      <path d="M6 6h2v12H6zm3.5 6l8.5 6V6z" />
                    </svg>
                  </button>
                  <button
                    onClick={togglePlayPause}
                    className="cursor-pointer w-8 h-8 rounded-full flex items-center justify-center hover:opacity-80 transition-opacity"
                    style={{ background: 'rgba(212, 168, 83, 0.2)', border: '1px solid rgba(212, 168, 83, 0.3)' }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="#d4a853">
                      {isPlaying ? (
                        <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z" />
                      ) : (
                        <path d="M8 5v14l11-7z" />
                      )}
                    </svg>
                  </button>
                  <button onClick={playNext} className="cursor-pointer p-1 hover:opacity-80 transition-opacity">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="rgba(212, 168, 83, 0.7)">
                      <path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z" />
                    </svg>
                  </button>
                </div>
              </div>
            )}

            {/* Track list */}
            <div className="overflow-y-auto" style={{ maxHeight: '360px' }}>
              {playerTracks.map((track, index) => (
                <button
                  key={track.youtubeId}
                  onClick={() => playTrack(index)}
                  className={`w-full flex items-center gap-3 px-5 py-3 text-left transition-all duration-200 cursor-pointer ${
                    currentTrack === index ? '' : 'hover:bg-[rgba(212,168,83,0.05)]'
                  }`}
                  style={{
                    background: currentTrack === index ? 'rgba(212, 168, 83, 0.08)' : undefined,
                    borderLeft: currentTrack === index ? '2px solid #d4a853' : '2px solid transparent',
                  }}
                >
                  {/* Track number or play icon */}
                  <span className="w-5 text-center shrink-0">
                    {currentTrack === index && isPlaying ? (
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="#d4a853">
                        <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z" />
                      </svg>
                    ) : (
                      <span
                        className="text-xs font-mono"
                        style={{ color: currentTrack === index ? '#d4a853' : 'rgba(255,255,255,0.3)' }}
                      >
                        {String(index + 1).padStart(2, '0')}
                      </span>
                    )}
                  </span>

                  <div className="flex-1 min-w-0">
                    <p
                      className="text-xs font-medium truncate"
                      style={{ color: currentTrack === index ? '#d4a853' : 'rgba(255,255,255,0.8)' }}
                    >
                      {track.title}
                    </p>
                    <p className="text-[10px] truncate" style={{ color: 'rgba(255,255,255,0.35)' }}>
                      {track.artist}
                    </p>
                  </div>

                  <span
                    className="text-[10px] font-mono shrink-0"
                    style={{ color: 'rgba(255,255,255,0.25)' }}
                  >
                    {track.duration}
                  </span>
                </button>
              ))}
            </div>

            {/* Footer note */}
            <div
              className="px-5 py-2 text-center"
              style={{ borderTop: '1px solid rgba(212, 168, 83, 0.08)' }}
            >
              <p className="text-[9px]" style={{ color: 'rgba(255,255,255,0.2)' }}>
                Powered by YouTube
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
