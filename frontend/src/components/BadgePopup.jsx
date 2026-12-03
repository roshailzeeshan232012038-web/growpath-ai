import { useEffect, useRef } from "react";

// "New badge unlocked!" pop-up shown on the result page.
// Accessible: it is a dialog, the button gets focus, and Escape or "Awesome!" closes it.
function BadgePopup({ badges, onClose }) {
  const buttonRef = useRef(null);

  useEffect(() => {
    buttonRef.current?.focus();
    function onKey(event) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div className="popup-backdrop" onClick={onClose}>
      <div
        className="popup"
        role="dialog"
        aria-modal="true"
        aria-labelledby="badge-popup-title"
        onClick={(event) => event.stopPropagation()} // clicks inside the box don't close it
      >
        <h2 id="badge-popup-title">
          {badges.length === 1 ? "New badge unlocked!" : `${badges.length} new badges unlocked!`} 🏅
        </h2>
        {badges.map((badge) => (
          <div key={badge.code} className="popup-badge">
            <span className="popup-badge-emoji" aria-hidden="true">{badge.emoji}</span>
            <p className="popup-badge-name">{badge.name}</p>
            <p className="hint">{badge.description}</p>
          </div>
        ))}
        <button ref={buttonRef} type="button" onClick={onClose}>Awesome! 🎉</button>
      </div>
    </div>
  );
}

export default BadgePopup;
