import { useEffect, useRef } from 'react';

export default function FloatingLogo() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const size = 120;
    canvas.width = size;
    canvas.height = size;

    let angle = 0;
    let animId: number;

    const drawLogo = () => {
      ctx.clearRect(0, 0, size, size);

      const cx = size / 2;
      const cy = size / 2;
      const radius = 45;

      // 3D rotation effect: scale X based on cos(angle)
      const scaleX = Math.cos(angle);
      const absScale = Math.abs(scaleX);

      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(scaleX, 1);

      // Outer ring with glow
      ctx.shadowColor = 'rgba(212, 168, 83, 0.6)';
      ctx.shadowBlur = 15;
      ctx.beginPath();
      ctx.arc(0, 0, radius, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(212, 168, 83, ${0.4 + absScale * 0.4})`;
      ctx.lineWidth = 2;
      ctx.stroke();

      // Inner ring
      ctx.shadowBlur = 8;
      ctx.beginPath();
      ctx.arc(0, 0, radius - 8, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(212, 168, 83, ${0.2 + absScale * 0.3})`;
      ctx.lineWidth = 1;
      ctx.stroke();

      // Fill background
      ctx.shadowBlur = 0;
      ctx.beginPath();
      ctx.arc(0, 0, radius - 8, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(10, 10, 10, ${0.7 + absScale * 0.2})`;
      ctx.fill();

      // Kanji character 始
      ctx.shadowColor = 'rgba(212, 168, 83, 0.8)';
      ctx.shadowBlur = 10;
      ctx.font = 'bold 36px "Noto Sans JP", sans-serif';
      ctx.fillStyle = `rgba(212, 168, 83, ${0.5 + absScale * 0.5})`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('始', 0, 2);

      // "HAJIME" text below kanji (smaller)
      ctx.shadowBlur = 5;
      ctx.font = 'bold 7px "Oswald", sans-serif';
      ctx.letterSpacing = '2px';
      ctx.fillStyle = `rgba(212, 168, 83, ${0.3 + absScale * 0.4})`;
      ctx.fillText('H A J I M E', 0, 28);

      ctx.restore();

      // Decorative orbiting dot
      const orbitRadius = radius + 5;
      const dotAngle = angle * 3;
      const dotX = cx + Math.cos(dotAngle) * orbitRadius;
      const dotY = cy + Math.sin(dotAngle) * orbitRadius * 0.3 + Math.cos(dotAngle) * orbitRadius * 0.1;

      ctx.beginPath();
      ctx.arc(dotX, dotY, 2, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(212, 168, 83, 0.6)';
      ctx.shadowColor = 'rgba(212, 168, 83, 0.8)';
      ctx.shadowBlur = 8;
      ctx.fill();

      angle += 0.015;
      animId = requestAnimationFrame(drawLogo);
    };

    drawLogo();

    return () => cancelAnimationFrame(animId);
  }, []);

  return (
    <div
      className="fixed z-30 pointer-events-none"
      style={{
        right: '20px',
        top: '50%',
        transform: 'translateY(-50%)',
      }}
    >
      <canvas
        ref={canvasRef}
        width={120}
        height={120}
        style={{
          filter: 'drop-shadow(0 0 20px rgba(212, 168, 83, 0.2))',
          animation: 'float 6s ease-in-out infinite',
        }}
      />
    </div>
  );
}
