import { useEffect } from "react";

// Shows the pieces falling, then tells the parent to clear them after about 2 seconds.
// No library needed: each piece is a small coloured box moved by a CSS animation.
function Confetti({ pieces, onDone }) {
  useEffect(() => {
    if (pieces.length === 0) return;
    const timer = setTimeout(onDone, 2200);
    return () => clearTimeout(timer);
  }, [pieces, onDone]);

  if (pieces.length === 0) return null;

  return (
    <div className="landing-confetti" aria-hidden="true">
      {pieces.map((p) => (
        <span
          key={p.id}
          style={{
            left: `${p.left}%`,
            background: p.colour,
            animationDelay: `${p.delay}s`,
            animationDuration: `${p.duration}s`,
            "--turn": p.turn,
          }}
        />
      ))}
    </div>
  );
}

export default Confetti;
