const COLOURS = ["#2e8b57", "#ffd23f", "#38bdf8", "#fb923c", "#f472b6"];

// Makes a list of random confetti pieces. Called from a click handler, not during render.
export function makeConfetti(count = 30) {
  return Array.from({ length: count }, (_, id) => ({
    id,
    left: Math.random() * 100,           // % from the left
    delay: Math.random() * 0.3,          // seconds
    duration: 1.2 + Math.random() * 0.8, // seconds
    colour: COLOURS[id % COLOURS.length],
    turn: Math.random() > 0.5 ? 1 : -1,
  }));
}
