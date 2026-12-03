// Shows every badge: earned ones in colour, locked ones greyed out with how to earn them.
function BadgeShelf({ badges }) {
  return (
    <ul className="badge-shelf">
      {badges.map((badge) => (
        <li key={badge.code} className={`shelf-badge ${badge.earned ? "is-earned" : "is-locked"}`}>
          <span className="shelf-emoji" aria-hidden="true">{badge.emoji}</span>
          <span className="shelf-name">{badge.name}</span>
          {badge.earned ? (
            <span className="shelf-detail">Earned {badge.earned_at}</span>
          ) : (
            <>
              <span className="shelf-lock">🔒 Locked</span>
              <span className="shelf-detail">{badge.description}</span>
            </>
          )}
        </li>
      ))}
    </ul>
  );
}

export default BadgeShelf;
