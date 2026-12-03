const LABELS = {
  not_started: { text: "Not started", icon: "⚪" },
  needs_revision: { text: "Needs revision", icon: "🔴" },
  practising: { text: "Practising", icon: "🟡" },
  mastered: { text: "Mastered", icon: "🟢" },
};

// A small coloured label showing how well a topic is going.
function StatusBadge({ status }) {
  const label = LABELS[status] || LABELS.not_started;
  return (
    <span className={`badge badge-${status}`}>
      {label.icon} {label.text}
    </span>
  );
}

export default StatusBadge;
